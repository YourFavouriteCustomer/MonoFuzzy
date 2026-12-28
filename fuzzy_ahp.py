import io
import sqlite3
import textwrap

import matplotlib
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from database import verify_alternative_ranking, verify_criteria_ranking
from PySide6.QtGui import QPalette, QPixmap
from PySide6.QtWidgets import QApplication

matplotlib.use("Agg")


def _fuzzy_geometric_mean_weights(items: list[tuple[int, str]], expert_matrices: list[np.ndarray]) -> list[dict]:
    """Derive fuzzy local priorities and their normalized centroid scores."""
    n = len(items)
    if n == 0:
        return []
    if n == 1:
        return [
            {
                "id": items[0][0],
                "name": items[0][1],
                "fuzzy": (1.0, 1.0, 1.0),
                "crisp": 1.0,
            }
        ]

    if not expert_matrices:
        agg_matrix = np.ones((n, n, 3), dtype=float)
    else:
        stacked = np.stack(expert_matrices, axis=0)
        agg_matrix = np.prod(stacked, axis=0) ** (1.0 / len(expert_matrices))

    r = np.prod(agg_matrix, axis=1) ** (1.0 / n)
    s_l, s_m, s_u = np.sum(r, axis=0)

    w_l = r[:, 0] / s_u if s_u > 0 else np.zeros(n)
    w_m = r[:, 1] / s_m if s_m > 0 else np.zeros(n)
    w_u = r[:, 2] / s_l if s_l > 0 else np.zeros(n)

    coa = (w_l + w_m + w_u) / 3.0
    total_coa = float(np.sum(coa))
    crisp = coa / total_coa if total_coa > 0 else np.full(n, 1.0 / n)

    results = []
    for idx, (item_id, name) in enumerate(items):
        results.append(
            {
                "id": item_id,
                "name": name,
                "fuzzy": (float(w_l[idx]), float(w_m[idx]), float(w_u[idx])),
                "crisp": float(crisp[idx]),
            }
        )
    return results


def compute_fuzzy_ahp_results(conn: sqlite3.Connection) -> dict:
    goal_row = conn.execute("SELECT value FROM metadata WHERE key = 'goal'").fetchone()
    goal = goal_row[0].strip() if goal_row and goal_row[0] else ""

    criteria = conn.execute("SELECT id, name FROM criteria ORDER BY id").fetchall()
    alternatives = conn.execute("SELECT id, name FROM alternatives ORDER BY id").fetchall()
    terms = {
        tid: (float(l_val), float(m_val), float(u_val))
        for tid, l_val, m_val, u_val in conn.execute("SELECT id, l, m, u FROM terms")
    }
    experts = conn.execute("SELECT id, username, public_key FROM users WHERE role = 'Expert' ORDER BY id").fetchall()

    n_c = len(criteria)
    n_a = len(alternatives)
    c_idx = {cid: i for i, (cid, _) in enumerate(criteria)}
    a_idx = {aid: i for i, (aid, _) in enumerate(alternatives)}

    expected_c_pairs = n_c * (n_c - 1) // 2
    expected_a_pairs = n_a * (n_a - 1) // 2

    valid_criteria_matrices: list[np.ndarray] = []
    valid_alt_matrices: dict[int, list[np.ndarray]] = {cid: [] for cid, _ in criteria}
    tampered_experts: list[str] = []

    for user_id, username, pub_key in experts:
        c_rows = conn.execute(
            "SELECT a_id, b_id, term_id, signature FROM criteria_rankings WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        a_rows = conn.execute(
            "SELECT criterion_id, a_id, b_id, term_id, signature FROM alternative_rankings WHERE user_id = ?",
            (user_id,),
        ).fetchall()

        if not c_rows and not a_rows:
            continue

        signature_ok = True
        for a_id, b_id, term_id, sig in c_rows:
            if not verify_criteria_ranking(pub_key, user_id, a_id, b_id, term_id, sig):
                signature_ok = False
                break

        if signature_ok:
            for crit_id, a_id, b_id, term_id, sig in a_rows:
                if not verify_alternative_ranking(pub_key, user_id, crit_id, a_id, b_id, term_id, sig):
                    signature_ok = False
                    break

        if not signature_ok:
            tampered_experts.append(username)
            continue

        if n_c >= 2 and len(c_rows) == expected_c_pairs:
            c_mat = np.ones((n_c, n_c, 3), dtype=float)
            for a_id, b_id, term_id, _ in c_rows:
                if a_id in c_idx and b_id in c_idx and term_id in terms:
                    i, j = c_idx[a_id], c_idx[b_id]
                    l_v, m_v, u_v = terms[term_id]
                    c_mat[i, j] = (l_v, m_v, u_v)
                    c_mat[j, i] = (1.0 / u_v, 1.0 / m_v, 1.0 / l_v)
            valid_criteria_matrices.append(c_mat)

            if n_a >= 2 and len(a_rows) == n_c * expected_a_pairs:
                by_crit: dict[int, list[tuple[int, int, int]]] = {cid: [] for cid, _ in criteria}
                for crit_id, a_id, b_id, term_id, _ in a_rows:
                    if crit_id in by_crit:
                        by_crit[crit_id].append((a_id, b_id, term_id))

                if all(len(pairs) == expected_a_pairs for pairs in by_crit.values()):
                    for crit_id, pairs in by_crit.items():
                        a_mat = np.ones((n_a, n_a, 3), dtype=float)
                        for a_id, b_id, term_id in pairs:
                            if a_id in a_idx and b_id in a_idx and term_id in terms:
                                i, j = a_idx[a_id], a_idx[b_id]
                                l_v, m_v, u_v = terms[term_id]
                                a_mat[i, j] = (l_v, m_v, u_v)
                                a_mat[j, i] = (1.0 / u_v, 1.0 / m_v, 1.0 / l_v)
                        valid_alt_matrices[crit_id].append(a_mat)

    criteria_weights = _fuzzy_geometric_mean_weights(criteria, valid_criteria_matrices)

    alternatives_weights: list[dict] = []
    if n_a > 0 and n_c > 0:
        global_crisp = np.zeros(n_a, dtype=float)
        c_weight_map = {item["id"]: item for item in criteria_weights}

        for crit_id, _ in criteria:
            local_alt_weights = _fuzzy_geometric_mean_weights(alternatives, valid_alt_matrices.get(crit_id, []))
            criterion_crisp = c_weight_map[crit_id]["crisp"]
            for alt_idx, alt_item in enumerate(local_alt_weights):
                global_crisp[alt_idx] += criterion_crisp * alt_item["crisp"]

        total_score = float(np.sum(global_crisp))
        crisp_scores = global_crisp / total_score if total_score > 0 else np.full(n_a, 1.0 / n_a)

        for idx, (alt_id, alt_name) in enumerate(alternatives):
            alternatives_weights.append(
                {
                    "id": alt_id,
                    "name": alt_name,
                    "crisp": float(crisp_scores[idx]),
                }
            )

    criteria_ranked = sorted(criteria_weights, key=lambda x: x["crisp"], reverse=True)
    alternatives_ranked = sorted(alternatives_weights, key=lambda x: x["crisp"], reverse=True)

    return {
        "goal": goal,
        "criteria_ranked": criteria_ranked,
        "alternatives_ranked": alternatives_ranked,
        "tampered_experts": tampered_experts,
        "expert_count": len(valid_criteria_matrices),
    }


def _theme_colors() -> dict[str, str | bool]:
    app = QApplication.instance()
    if app is not None:
        palette = app.palette()
        win_color = palette.color(QPalette.ColorRole.Window)
        txt_color = palette.color(QPalette.ColorRole.WindowText)
        is_dark = win_color.lightness() < 128
        fg = txt_color.name()
        bg = win_color.name()
    else:
        is_dark = False
        fg = "#1e293b"
        bg = "#ffffff"

    if is_dark:
        return {
            "is_dark": True,
            "bg": bg,
            "fg": fg,
            "muted": "#94a3b8",
            "bar_primary": "#3b82f6",
            "bar_secondary": "#475569",
            "goal_bg": "#1e3a8a",
            "goal_border": "#60a5fa",
            "crit_bg": "#422006",
            "crit_border": "#f59e0b",
            "alt_win_bg": "#064e3b",
            "alt_win_border": "#34d399",
            "alt_bg": "#1e293b",
            "alt_border": "#64748b",
        }
    return {
        "is_dark": False,
        "bg": bg,
        "fg": fg,
        "muted": "#64748b",
        "bar_primary": "#2563eb",
        "bar_secondary": "#94a3b8",
        "goal_bg": "#dbeafe",
        "goal_border": "#1d4ed8",
        "crit_bg": "#fef3c7",
        "crit_border": "#d97706",
        "alt_win_bg": "#dcfce7",
        "alt_win_border": "#15803d",
        "alt_bg": "#f1f5f9",
        "alt_border": "#64748b",
    }


def _fig_to_pixmap(fig: plt.Figure, dpi: int = 100) -> QPixmap:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, transparent=True)
    plt.close(fig)
    pixmap = QPixmap()
    pixmap.loadFromData(buf.getvalue(), "PNG")
    return pixmap


def render_score_plot(items_ranked: list[dict], width_px: int = 520, height_px: int = 300) -> QPixmap:
    theme = _theme_colors()
    dpi = 100
    w_in = max(width_px, 260) / dpi
    h_in = max(height_px, 180) / dpi
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)

    if not items_ranked:
        ax.text(0.5, 0.5, "N/A", ha="center", va="center", fontsize=11, color=theme["fg"])
        ax.axis("off")
        return _fig_to_pixmap(fig, dpi)

    names = [textwrap.fill(item["name"], width=18, break_long_words=False) for item in reversed(items_ranked)]
    scores = [item["crisp"] * 100.0 for item in reversed(items_ranked)]

    y_pos = np.arange(len(names))
    bars = ax.barh(
        y_pos,
        scores,
        color=theme["bar_primary"],
        height=0.55,
        edgecolor=theme["fg"],
        linewidth=0.8,
    )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=9, color=theme["fg"])
    ax.tick_params(axis="x", colors=theme["fg"], labelsize=8.5)
    ax.tick_params(axis="y", colors=theme["fg"])
    ax.set_xlabel("%", fontsize=9, color=theme["fg"])

    max_score = max(scores) if scores else 100.0
    ax.set_xlim(0, max(max_score * 1.24, 10.0))
    ax.grid(axis="x", linestyle="--", alpha=0.25, color=theme["muted"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(theme["muted"])
    ax.spines["bottom"].set_color(theme["muted"])

    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_width() + max_score * 0.02,
            bar.get_y() + bar.get_height() / 2.0,
            f"{score:.1f}%",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color=theme["fg"],
        )

    fig.tight_layout(pad=0.6)
    return _fig_to_pixmap(fig, dpi)


def render_hierarchy_plot(
    goal: str,
    criteria_ranked: list[dict],
    alternatives_ranked: list[dict],
    width_px: int = 560,
    height_px: int = 360,
) -> QPixmap:
    theme = _theme_colors()
    dpi = 100
    w_in = max(width_px, 260) / dpi
    h_in = max(height_px, 180) / dpi
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    ax.axis("off")

    has_alts = len(alternatives_ranked) > 0
    y_goal = 0.84 if has_alts else 0.74
    y_crit = 0.48 if has_alts else 0.26
    y_alt = 0.14

    def draw_node(
        x: float,
        y: float,
        text: str,
        bg_color: str,
        border_color: str,
        w: float,
        h: float,
        font_size: float = 8.5,
    ):
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.015,rounding_size=0.02",
            facecolor=bg_color,
            edgecolor=border_color,
            linewidth=1.3,
            zorder=3,
        )
        ax.add_patch(box)
        ax.text(
            x,
            y,
            text,
            ha="center",
            va="center",
            fontsize=font_size,
            fontweight="bold",
            color=theme["fg"],
            zorder=4,
        )

    # Goal node
    wrapped_goal = textwrap.fill(goal, width=38, break_long_words=False)
    goal_lines = wrapped_goal.count("\n") + 1
    goal_w = min(0.84, max(0.38, len(goal) * 0.018))
    goal_h = max(0.13, 0.055 * goal_lines + 0.04)
    draw_node(
        0.5,
        y_goal,
        wrapped_goal,
        str(theme["goal_bg"]),
        str(theme["goal_border"]),
        w=goal_w,
        h=goal_h,
        font_size=8.5,
    )

    n_c = len(criteria_ranked)
    crit_w = min(0.26, 0.82 / max(n_c, 1))
    crit_margin = crit_w / 2 + 0.04
    crit_xs = np.linspace(crit_margin, 1.0 - crit_margin, n_c) if n_c > 1 else [0.5]
    crit_wrap_chars = max(14, int(crit_w * 75))
    crit_font = 8.0 if n_c <= 4 else max(6.5, 9.5 - 0.5 * n_c)

    n_a = len(alternatives_ranked)
    alt_w = min(0.26, 0.82 / max(n_a, 1))
    alt_margin = alt_w / 2 + 0.04
    alt_xs = np.linspace(alt_margin, 1.0 - alt_margin, n_a) if n_a > 1 else [0.5]
    alt_wrap_chars = max(14, int(alt_w * 75))
    alt_font = 8.0 if n_a <= 4 else max(6.5, 9.5 - 0.5 * n_a)

    crit_h = 0.14
    alt_h = 0.14

    for cx, c_item in zip(crit_xs, criteria_ranked):
        ax.annotate(
            "",
            xy=(cx, y_crit + crit_h / 2 + 0.015),
            xytext=(0.5, y_goal - goal_h / 2 - 0.015),
            arrowprops={"arrowstyle": "->", "color": theme["fg"], "lw": 1.2, "alpha": 0.8},
            zorder=1,
        )
        c_label = textwrap.fill(c_item["name"], width=crit_wrap_chars, break_long_words=False)
        draw_node(
            cx,
            y_crit,
            c_label,
            str(theme["crit_bg"]),
            str(theme["crit_border"]),
            w=crit_w,
            h=crit_h,
            font_size=crit_font,
        )

        if has_alts:
            for ax_pos in alt_xs:
                ax.annotate(
                    "",
                    xy=(ax_pos, y_alt + alt_h / 2 + 0.015),
                    xytext=(cx, y_crit - crit_h / 2 - 0.015),
                    arrowprops={"arrowstyle": "->", "color": theme["muted"], "lw": 0.9, "alpha": 0.65},
                    zorder=1,
                )

    if has_alts:
        for ax_pos, a_item in zip(alt_xs, alternatives_ranked):
            a_label = textwrap.fill(a_item["name"], width=alt_wrap_chars, break_long_words=False)
            draw_node(
                ax_pos,
                y_alt,
                a_label,
                str(theme["alt_bg"]),
                str(theme["alt_border"]),
                w=alt_w,
                h=alt_h,
                font_size=alt_font,
            )

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0.0, 1.0)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return _fig_to_pixmap(fig, dpi)

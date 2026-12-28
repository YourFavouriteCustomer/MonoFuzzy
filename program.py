import sqlite3
import sys
from pathlib import Path

from database import (
    authenticate_user,
    calculate_step_consistency_ratio,
    connect_db,
    create_new_database,
    create_user_credentials,
    ensure_expert_default_rankings,
    has_password,
    has_user_completed_rankings,
    upsert_alternative_ranking,
    upsert_criteria_ranking,
)
from fuzzy_ahp import compute_fuzzy_ahp_results, render_hierarchy_plot, render_score_plot
from PySide6.QtCore import QLibraryInfo, QLocale, QRegularExpression, QSettings, QSize, Qt, QTranslator
from PySide6.QtGui import (
    QCloseEvent,
    QRegularExpressionValidator,
    QResizeEvent,
    QStandardItem,
    QStandardItemModel,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QHeaderView,
    QLabel,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableView,
)
from uis.ui_auth_dialog import Ui_Dialog
from uis.ui_program import Ui_MainWindow


def set_layout_hidden(layout, hidden: bool):
    for i in range(layout.count()):
        item = layout.itemAt(i)
        if item.widget():
            item.widget().setHidden(hidden)
        elif item.layout():
            set_layout_hidden(item.layout(), hidden)


class AuthDialog(QDialog):
    def __init__(self, parent=None, is_setup: bool = False):
        super().__init__(parent)

        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

        rx = QRegularExpression(r"[A-Za-z0-9_.\-]{5,20}")
        self.ui.username_lineedit.setValidator(QRegularExpressionValidator(rx, self.ui.username_lineedit))
        self.ui.log_in_button.setEnabled(False)
        self.ui.username_lineedit.textChanged.connect(
            lambda: self.ui.log_in_button.setEnabled(self.ui.username_lineedit.hasAcceptableInput())
        )

        if is_setup:
            self.setWindowTitle(self.tr("Create Admin Account"))
            self.ui.log_in_button.setText(self.tr("Create"))
        else:
            self.setWindowTitle(self.tr("Log in"))

        self.ui.log_in_button.clicked.connect(self.accept)
        self.ui.cancel_button.clicked.connect(self.reject)

    def get_credentials(self) -> tuple[str, str]:
        return self.ui.username_lineedit.text().strip(), self.ui.password_lineedit.text()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        set_layout_hidden(self.ui.topbar, True)

        settings_dir = (
            Path(sys.executable).resolve().parent
            if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parent
        )
        settings_path = settings_dir / "settings.ini"
        self.settings = QSettings(str(settings_path), QSettings.Format.IniFormat)
        self.browse_option = self.tr("Browse for another file...")

        self.conn: sqlite3.Connection | None = None
        self.current_user: dict | None = None
        self.has_unsaved_changes: bool = False
        self._updating_models: bool = False

        self.recent_model = QStandardItemModel(self)
        self.ui.listView.setModel(self.recent_model)
        self.load_recent_files()

        self._setup_admin_views()
        self._setup_viewer_views()

        self.expert_grid_layout = QGridLayout()
        self.expert_grid_layout.setSpacing(12)
        self.ui.verticalLayout_10.addLayout(self.expert_grid_layout)
        self.ui.verticalLayout_10.addStretch()

        self.ui.expert_tab_list.currentRowChanged.connect(self._on_expert_tab_changed)

        self.ui.new_button.clicked.connect(self.new_file)
        self.ui.open_button.clicked.connect(self.open_file)
        self.ui.listView.doubleClicked.connect(self.open_file)
        self.ui.log_out_button.clicked.connect(self.log_out)

    def _setup_viewer_views(self):
        self.final_ranking_model = QStandardItemModel(self)
        self.criteria_ranking_model = QStandardItemModel(self)

        self.ui.final_tableview.setModel(self.final_ranking_model)
        self.ui.criteria_tableview.setModel(self.criteria_ranking_model)

        for label in (self.ui.plot, self.ui.hierarchy):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setMinimumSize(QSize(260, 180))
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)

        self._viewer_results: dict | None = None

    def _setup_admin_views(self):
        rx = QRegularExpression(r"[A-Za-z0-9_.\-]{5,20}")
        self.ui.username_lineedit.setValidator(QRegularExpressionValidator(rx, self.ui.username_lineedit))
        self.ui.add_user_button.setEnabled(False)
        self.ui.username_lineedit.textChanged.connect(
            lambda: self.ui.add_user_button.setEnabled(self.ui.username_lineedit.hasAcceptableInput())
        )

        self.criteria_model = QStandardItemModel(self)
        self.alternatives_model = QStandardItemModel(self)
        self.users_model = QStandardItemModel(self)
        self.terms_model = QStandardItemModel(self)

        self.ui.criteria_listview.setModel(self.criteria_model)
        self.ui.alternatives_listview.setModel(self.alternatives_model)
        self.ui.user_tableview.setModel(self.users_model)
        self.ui.terms_tableview.setModel(self.terms_model)

        for view in (self.ui.criteria_listview, self.ui.alternatives_listview):
            view.horizontalHeader().setVisible(False)
            view.verticalHeader().setVisible(False)

        for view in (self.ui.user_tableview, self.ui.terms_tableview):
            view.verticalHeader().setVisible(False)

        self.criteria_model.itemChanged.connect(self._on_criterion_changed)
        self.alternatives_model.itemChanged.connect(self._on_alternative_changed)
        self.users_model.itemChanged.connect(self._on_user_changed)
        self.terms_model.itemChanged.connect(self._on_term_changed)

        self.ui.goal_lineedit.textEdited.connect(self._on_goal_edited)
        self.ui.add_criterion_button.clicked.connect(self.add_criterion)
        self.ui.criterion_lineedit.returnPressed.connect(self.add_criterion)
        self.ui.add_alternative_button.clicked.connect(self.add_alternative)
        self.ui.alternative_lineedit.returnPressed.connect(self.add_alternative)
        self.ui.add_user_button.clicked.connect(self.add_user)
        self.ui.add_term_button.clicked.connect(self.add_term)

    def _configure_action_column(self, view: QTableView):
        header = view.horizontalHeader()
        col_count = view.model().columnCount()
        if col_count == 0:
            return
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, col_count):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

    def _make_delete_button(self, callback) -> QPushButton:
        btn = QPushButton(self.tr("Delete"))
        btn.clicked.connect(callback)
        return btn

    def load_admin_data(self):
        if not self.conn:
            return

        self._updating_models = True
        try:
            row = self.conn.execute("SELECT value FROM metadata WHERE key = 'goal'").fetchone()
            self.ui.goal_lineedit.setText(row[0] if row else "")

            # Criteria
            self.criteria_model.clear()
            self.criteria_model.setColumnCount(2)
            for crit_id, name in self.conn.execute("SELECT id, name FROM criteria ORDER BY id"):
                name_item = QStandardItem(name)
                name_item.setData(crit_id, Qt.ItemDataRole.UserRole)
                action_item = QStandardItem()
                action_item.setEditable(False)
                self.criteria_model.appendRow([name_item, action_item])
                idx = self.criteria_model.index(self.criteria_model.rowCount() - 1, 1)
                self.ui.criteria_listview.setIndexWidget(
                    idx, self._make_delete_button(lambda _, cid=crit_id: self.delete_criterion(cid))
                )
            self._configure_action_column(self.ui.criteria_listview)

            # Alternatives
            self.alternatives_model.clear()
            self.alternatives_model.setColumnCount(2)
            for alt_id, name in self.conn.execute("SELECT id, name FROM alternatives ORDER BY id"):
                name_item = QStandardItem(name)
                name_item.setData(alt_id, Qt.ItemDataRole.UserRole)
                action_item = QStandardItem()
                action_item.setEditable(False)
                self.alternatives_model.appendRow([name_item, action_item])
                idx = self.alternatives_model.index(self.alternatives_model.rowCount() - 1, 1)
                self.ui.alternatives_listview.setIndexWidget(
                    idx, self._make_delete_button(lambda _, aid=alt_id: self.delete_alternative(aid))
                )
            self._configure_action_column(self.ui.alternatives_listview)

            # Users
            self.users_model.clear()
            self.users_model.setHorizontalHeaderLabels(
                [self.tr("Username"), self.tr("Role"), self.tr("Password Set"), self.tr("Voted"), ""]
            )
            for uid, uname, role, salt, pub_key in self.conn.execute(
                "SELECT id, username, role, salt, public_key FROM users ORDER BY id"
            ):
                uname_item = QStandardItem(uname)
                uname_item.setData(uid, Qt.ItemDataRole.UserRole)

                role_item = QStandardItem(self.tr(role))
                role_item.setEditable(False)

                pwd_text = self.tr("Yes") if has_password(salt, pub_key) else self.tr("No")
                pwd_item = QStandardItem(pwd_text)
                pwd_item.setEditable(False)

                if role == "Expert":
                    voted_text = self.tr("Yes") if has_user_completed_rankings(self.conn, uid) else self.tr("No")
                else:
                    voted_text = "-"
                voted_item = QStandardItem(voted_text)
                voted_item.setEditable(False)

                action_item = QStandardItem()
                action_item.setEditable(False)

                self.users_model.appendRow([uname_item, role_item, pwd_item, voted_item, action_item])
                if not self.current_user or uid != self.current_user["id"]:
                    idx = self.users_model.index(self.users_model.rowCount() - 1, 4)
                    self.ui.user_tableview.setIndexWidget(
                        idx, self._make_delete_button(lambda _, u_id=uid: self.delete_user(u_id))
                    )
            self._configure_action_column(self.ui.user_tableview)

            # Terms
            self.terms_model.clear()
            self.terms_model.setHorizontalHeaderLabels(
                [self.tr("Term"), self.tr("Min"), self.tr("Mode"), self.tr("Max"), ""]
            )
            for tid, name, l_val, m_val, u_val in self.conn.execute("SELECT id, name, l, m, u FROM terms ORDER BY id"):
                name_item = QStandardItem(name)
                name_item.setData(tid, Qt.ItemDataRole.UserRole)
                l_item = QStandardItem(str(l_val))
                m_item = QStandardItem(str(m_val))
                u_item = QStandardItem(str(u_val))
                action_item = QStandardItem()
                action_item.setEditable(False)

                self.terms_model.appendRow([name_item, l_item, m_item, u_item, action_item])
                idx = self.terms_model.index(self.terms_model.rowCount() - 1, 4)
                self.ui.terms_tableview.setIndexWidget(
                    idx, self._make_delete_button(lambda _, t_id=tid: self.delete_term(t_id))
                )
            self._configure_action_column(self.ui.terms_tableview)
        finally:
            self._updating_models = False

    def _on_goal_edited(self, text: str):
        if not self.conn:
            return
        self.conn.execute(
            "UPDATE metadata SET value = ? WHERE key = 'goal'",
            (text.strip(),),
        )
        self.has_unsaved_changes = True

    def add_criterion(self):
        if not self.conn:
            return
        name = self.ui.criterion_lineedit.text().strip()
        if not name:
            return
        try:
            self.conn.execute("INSERT INTO criteria (name) VALUES (?)", (name,))
            self.has_unsaved_changes = True
            self.ui.criterion_lineedit.clear()
            self.load_admin_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This criterion already exists."))

    def _on_criterion_changed(self, item: QStandardItem):
        if self._updating_models or not self.conn or item.column() != 0:
            return
        crit_id = item.data(Qt.ItemDataRole.UserRole)
        new_name = item.text().strip()
        if not new_name:
            self.load_admin_data()
            return
        try:
            self.conn.execute("UPDATE criteria SET name = ? WHERE id = ?", (new_name, crit_id))
            self.has_unsaved_changes = True
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This criterion already exists."))
            self.load_admin_data()

    def delete_criterion(self, crit_id: int):
        if not self.conn:
            return
        self.conn.execute("DELETE FROM criteria WHERE id = ?", (crit_id,))
        self.has_unsaved_changes = True
        self.load_admin_data()

    def add_alternative(self):
        if not self.conn:
            return
        name = self.ui.alternative_lineedit.text().strip()
        if not name:
            return
        try:
            self.conn.execute("INSERT INTO alternatives (name) VALUES (?)", (name,))
            self.has_unsaved_changes = True
            self.ui.alternative_lineedit.clear()
            self.load_admin_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This alternative already exists."))

    def _on_alternative_changed(self, item: QStandardItem):
        if self._updating_models or not self.conn or item.column() != 0:
            return
        alt_id = item.data(Qt.ItemDataRole.UserRole)
        new_name = item.text().strip()
        if not new_name:
            self.load_admin_data()
            return
        try:
            self.conn.execute("UPDATE alternatives SET name = ? WHERE id = ?", (new_name, alt_id))
            self.has_unsaved_changes = True
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This alternative already exists."))
            self.load_admin_data()

    def delete_alternative(self, alt_id: int):
        if not self.conn:
            return
        self.conn.execute("DELETE FROM alternatives WHERE id = ?", (alt_id,))
        self.has_unsaved_changes = True
        self.load_admin_data()

    def add_user(self):
        if not self.conn or not self.ui.username_lineedit.hasAcceptableInput():
            return
        username = self.ui.username_lineedit.text().strip()
        role_idx = self.ui.role_combobox.currentIndex()
        roles = ["Admin", "Expert", "Viewer"]
        role = roles[role_idx] if 0 <= role_idx < len(roles) else "Viewer"
        password = self.ui.password_lineedit.text()

        salt, public_key, _ = create_user_credentials(password)
        try:
            self.conn.execute(
                "INSERT INTO users (username, role, salt, public_key) VALUES (?, ?, ?, ?)",
                (username, role, salt, public_key),
            )
            self.has_unsaved_changes = True
            self.ui.username_lineedit.clear()
            self.ui.password_lineedit.clear()
            self.load_admin_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This username already exists."))

    def _on_user_changed(self, item: QStandardItem):
        if self._updating_models or not self.conn or item.column() != 0:
            return
        uid = item.data(Qt.ItemDataRole.UserRole)
        new_uname = item.text().strip()
        rx = QRegularExpression(r"^[A-Za-z0-9_.\-]{5,20}$")
        if not rx.match(new_uname).hasMatch():
            QMessageBox.warning(
                self,
                self.tr("Invalid Username"),
                self.tr("Username must be 5-20 characters (Latin letters, digits, -, _, .)."),
            )
            self.load_admin_data()
            return
        try:
            self.conn.execute("UPDATE users SET username = ? WHERE id = ?", (new_uname, uid))
            self.has_unsaved_changes = True
            if self.current_user and self.current_user["id"] == uid:
                self.current_user["username"] = new_uname
                self.ui.username.setText(new_uname)
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This username already exists."))
            self.load_admin_data()

    def delete_user(self, uid: int):
        if not self.conn:
            return
        self.conn.execute("DELETE FROM users WHERE id = ?", (uid,))
        self.has_unsaved_changes = True
        self.load_admin_data()

    def add_term(self):
        if not self.conn:
            return
        name = self.ui.term_lineedit.text().strip()
        l_val = self.ui.l_spinbox.value()
        m_val = self.ui.m_spinbox.value()
        u_val = self.ui.u_spinbox.value()
        if not name:
            return
        if not (l_val <= m_val <= u_val):
            QMessageBox.warning(self, self.tr("Invalid Term"), self.tr("Values must satisfy Min <= Mode <= Max."))
            return
        try:
            self.conn.execute(
                "INSERT INTO terms (name, l, m, u) VALUES (?, ?, ?, ?)",
                (name, l_val, m_val, u_val),
            )
            self.has_unsaved_changes = True
            self.ui.term_lineedit.clear()
            self.load_admin_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This term already exists."))

    def _on_term_changed(self, item: QStandardItem):
        if self._updating_models or not self.conn:
            return
        row = item.row()
        tid = self.terms_model.item(row, 0).data(Qt.ItemDataRole.UserRole)
        name = self.terms_model.item(row, 0).text().strip()
        try:
            l_val = int(self.terms_model.item(row, 1).text())
            m_val = int(self.terms_model.item(row, 2).text())
            u_val = int(self.terms_model.item(row, 3).text())
        except ValueError:
            self.load_admin_data()
            return

        if not name or not (1 <= l_val <= m_val <= u_val <= 9):
            QMessageBox.warning(
                self,
                self.tr("Invalid Term"),
                self.tr("Values must be integers between 1 and 9 satisfying Min <= Mode <= Max."),
            )
            self.load_admin_data()
            return

        try:
            self.conn.execute(
                "UPDATE terms SET name = ?, l = ?, m = ?, u = ? WHERE id = ?",
                (name, l_val, m_val, u_val, tid),
            )
            self.has_unsaved_changes = True
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, self.tr("Duplicate"), self.tr("This term already exists."))
            self.load_admin_data()

    def delete_term(self, tid: int):
        if not self.conn:
            return
        count = self.conn.execute("SELECT COUNT(*) FROM terms").fetchone()[0]
        if count <= 1:
            QMessageBox.warning(self, self.tr("Cannot Delete"), self.tr("At least one linguistic term must remain."))
            return
        try:
            self.conn.execute("DELETE FROM terms WHERE id = ?", (tid,))
            self.has_unsaved_changes = True
            self.load_admin_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                self.tr("Term in Use"),
                self.tr("This term cannot be deleted because it is used in existing expert rankings."),
            )

    def load_expert_data(self):
        if not self.conn or not self.current_user:
            return

        if ensure_expert_default_rankings(self.conn, self.current_user["id"], self.current_user["private_key"]):
            self.has_unsaved_changes = True

        self.ui.expert_tab_list.blockSignals(True)
        while self.ui.expert_tab_list.count() > 1:
            self.ui.expert_tab_list.takeItem(1)

        first_item = self.ui.expert_tab_list.item(0)
        if first_item:
            first_item.setData(Qt.ItemDataRole.UserRole, None)

        for crit_id, crit_name in self.conn.execute("SELECT id, name FROM criteria ORDER BY id"):
            item = QListWidgetItem(crit_name, self.ui.expert_tab_list)
            item.setData(Qt.ItemDataRole.UserRole, crit_id)

        self.ui.expert_tab_list.setCurrentRow(0)
        self.ui.expert_tab_list.blockSignals(False)
        self._on_expert_tab_changed(0)

    def _clear_expert_grid(self):
        while self.expert_grid_layout.count():
            layout_item = self.expert_grid_layout.takeAt(0)
            widget = layout_item.widget()
            if widget:
                widget.deleteLater()

    def _on_expert_tab_changed(self, row: int):
        if not self.conn or not self.current_user or row < 0:
            return

        self._clear_expert_grid()

        tab_item = self.ui.expert_tab_list.item(row)
        criterion_id = tab_item.data(Qt.ItemDataRole.UserRole) if tab_item else None
        user_id = self.current_user["id"]

        terms = self.conn.execute("SELECT id, name FROM terms ORDER BY m ASC, l ASC, u ASC, id ASC").fetchall()

        if criterion_id is None:
            items = self.conn.execute("SELECT id, name FROM criteria ORDER BY id").fetchall()
            saved_rows = self.conn.execute(
                "SELECT a_id, b_id, term_id FROM criteria_rankings WHERE user_id = ?",
                (user_id,),
            ).fetchall()
        else:
            items = self.conn.execute("SELECT id, name FROM alternatives ORDER BY id").fetchall()
            saved_rows = self.conn.execute(
                "SELECT a_id, b_id, term_id FROM alternative_rankings WHERE user_id = ? AND criterion_id = ?",
                (user_id, criterion_id),
            ).fetchall()

        pair_lookup: dict[tuple[int, int], tuple[bool, int]] = {}
        for a_id, b_id, term_id in saved_rows:
            if a_id < b_id:
                pair_lookup[(a_id, b_id)] = (False, term_id)
            else:
                pair_lookup[(b_id, a_id)] = (True, term_id)

        pair_idx = 0
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                id1, name1 = items[i]
                id2, name2 = items[j]
                is_swapped, selected_term_id = pair_lookup.get((id1, id2), (False, terms[0][0] if terms else 1))

                left_label = QLabel(name2 if is_swapped else name1, self.ui.comparision_scroll_area_contents)
                left_label.setMaximumSize(QSize(16777215, 28))
                left_label.setAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTrailing | Qt.AlignmentFlag.AlignVCenter
                )

                combo = QComboBox(self.ui.comparision_scroll_area_contents)
                combo.setMaximumSize(QSize(16777215, 28))
                selected_idx = 0
                for t_idx, (t_id, t_name) in enumerate(terms):
                    combo.addItem(t_name, t_id)
                    if t_id == selected_term_id:
                        selected_idx = t_idx
                combo.setCurrentIndex(selected_idx)

                right_label = QLabel(name1 if is_swapped else name2, self.ui.comparision_scroll_area_contents)
                right_label.setMaximumSize(QSize(16777215, 28))

                swap_cb = QCheckBox(self.tr("Swap"), self.ui.comparision_scroll_area_contents)
                swap_cb.setChecked(is_swapped)

                def make_handler(
                    c_id=criterion_id,
                    item1=(id1, name1),
                    item2=(id2, name2),
                    lbl_l=left_label,
                    lbl_r=right_label,
                    cb_term=combo,
                    cb_swap=swap_cb,
                ):
                    def handler():
                        swapped = cb_swap.isChecked()
                        lbl_l.setText(item2[1] if swapped else item1[1])
                        lbl_r.setText(item1[1] if swapped else item2[1])
                        favored_id = item2[0] if swapped else item1[0]
                        other_id = item1[0] if swapped else item2[0]
                        t_id = cb_term.currentData()
                        if t_id is not None:
                            self._update_pair_ranking(c_id, favored_id, other_id, int(t_id))

                    return handler

                on_change = make_handler()
                combo.currentIndexChanged.connect(lambda _idx, fn=on_change: fn())
                swap_cb.toggled.connect(lambda _checked, fn=on_change: fn())

                self.expert_grid_layout.addWidget(left_label, 2 * pair_idx, 0)
                self.expert_grid_layout.addWidget(combo, 2 * pair_idx, 1)
                self.expert_grid_layout.addWidget(right_label, 2 * pair_idx, 2)
                self.expert_grid_layout.addWidget(swap_cb, 2 * pair_idx + 1, 1)
                pair_idx += 1

        self._update_consistency_label(criterion_id)

    def _update_pair_ranking(self, criterion_id: int | None, a_id: int, b_id: int, term_id: int):
        if not self.conn or not self.current_user:
            return
        user_id = self.current_user["id"]
        private_key = self.current_user["private_key"]

        if criterion_id is None:
            upsert_criteria_ranking(self.conn, user_id, private_key, a_id, b_id, term_id)
        else:
            upsert_alternative_ranking(self.conn, user_id, private_key, criterion_id, a_id, b_id, term_id)

        self.has_unsaved_changes = True
        self._update_consistency_label(criterion_id)

    def _update_consistency_label(self, criterion_id: int | None):
        if not self.conn or not self.current_user:
            return
        cr = calculate_step_consistency_ratio(self.conn, self.current_user["id"], criterion_id)
        self.ui.consistency_ratio.setText(self.tr("Consistency ratio: ") + f"{cr:.3f}")

    def _check_expert_consistency_warnings(self) -> bool:
        if not self.conn or not self.current_user or self.current_user["role"] != "Expert":
            return True

        user_id = self.current_user["id"]
        inconsistent_tabs: list[str] = []

        first_item = self.ui.expert_tab_list.item(0)
        criteria_tab_name = first_item.text() if first_item else self.tr("Arranging criteria")
        cr_criteria = calculate_step_consistency_ratio(self.conn, user_id, None)
        if cr_criteria > 0.10:
            inconsistent_tabs.append(f"• {criteria_tab_name}: {cr_criteria:.3f}")

        for crit_id, crit_name in self.conn.execute("SELECT id, name FROM criteria ORDER BY id"):
            cr_alt = calculate_step_consistency_ratio(self.conn, user_id, crit_id)
            if cr_alt > 0.10:
                inconsistent_tabs.append(f"• {crit_name}: {cr_alt:.3f}")

        if not inconsistent_tabs:
            return True

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle(self.tr("Inconsistent Rankings"))
        msg.setText(
            self.tr("The following tabs have a Consistency Ratio above 0.10:\n\n") + "\n".join(inconsistent_tabs)
        )
        proceed_btn = msg.addButton(self.tr("Proceed anyway"), QMessageBox.ButtonRole.AcceptRole)
        msg.addButton(QMessageBox.StandardButton.Cancel)
        msg.exec()

        return msg.clickedButton() == proceed_btn

    def _populate_ranking_table(
        self,
        model: QStandardItemModel,
        view: QTableView,
        first_header: str,
        items_ranked: list[dict],
        show_fuzzy: bool = True,
    ):
        model.clear()
        headers = [first_header]
        if show_fuzzy:
            headers.append(self.tr("Fuzzy (l, m, u)"))
        headers.append(self.tr("Score"))
        model.setHorizontalHeaderLabels(headers)

        for item in items_ranked:
            name_item = QStandardItem(item["name"])
            name_item.setEditable(False)

            score_item = QStandardItem(f"{item['crisp']:.3f} ({item['crisp'] * 100:.1f}%)")
            score_item.setEditable(False)

            row_items = [name_item]
            if show_fuzzy:
                f_l, f_m, f_u = item["fuzzy"]
                fuzzy_item = QStandardItem(f"({f_l:.3f}, {f_m:.3f}, {f_u:.3f})")
                fuzzy_item.setEditable(False)
                row_items.append(fuzzy_item)
            row_items.append(score_item)
            model.appendRow(row_items)

        self._configure_action_column(view)

    def _refresh_viewer_pixmaps(self):
        if not self._viewer_results:
            return

        alternatives_ranked = self._viewer_results["alternatives_ranked"]
        criteria_ranked = self._viewer_results["criteria_ranked"]
        has_alternatives = len(alternatives_ranked) > 0
        plot_items = alternatives_ranked if has_alternatives else criteria_ranked

        plot_w = max(self.ui.plot.width(), 260)
        plot_h = max(self.ui.plot.height(), 180)
        self.ui.plot.setPixmap(render_score_plot(plot_items, plot_w, plot_h))

        hier_w = max(self.ui.hierarchy.width(), 260)
        hier_h = max(self.ui.hierarchy.height(), 180)
        goal_text = self._viewer_results["goal"] or self.ui.project_name.text()
        self.ui.hierarchy.setPixmap(
            render_hierarchy_plot(goal_text, criteria_ranked, alternatives_ranked, hier_w, hier_h)
        )

    def load_viewer_data(self):
        if not self.conn:
            return

        res = compute_fuzzy_ahp_results(self.conn)
        self._viewer_results = res

        if res["tampered_experts"]:
            QMessageBox.warning(
                self,
                self.tr("Integrity Warning"),
                self.tr("Tampered signatures detected and excluded for experts: ") + ", ".join(res["tampered_experts"]),
            )

        alternatives_ranked = res["alternatives_ranked"]
        criteria_ranked = res["criteria_ranked"]
        has_alternatives = len(alternatives_ranked) > 0

        self.ui.preferred_label.setHidden(not has_alternatives)
        self.ui.result.setHidden(not has_alternatives)
        self.ui.ranking_label.setHidden(not has_alternatives)
        self.ui.final_tableview.setHidden(not has_alternatives)

        if has_alternatives:
            winner = alternatives_ranked[0]
            self.ui.result.setText(f"{winner['name']} ({winner['crisp'] * 100:.1f}%)")
            self._populate_ranking_table(
                self.final_ranking_model,
                self.ui.final_tableview,
                self.tr("Alternative"),
                alternatives_ranked,
                show_fuzzy=False,
            )

        self._populate_ranking_table(
            self.criteria_ranking_model,
            self.ui.criteria_tableview,
            self.tr("Criterion"),
            criteria_ranked,
        )

        self._refresh_viewer_pixmaps()

    def resizeEvent(self, event: QResizeEvent):
        super().resizeEvent(event)
        if self.ui.stackedWidget.currentWidget() == self.ui.viewer_page:
            self._refresh_viewer_pixmaps()

    def _populate_recent_model(self, files: list[str]):
        self.recent_model.clear()

        browse_item = QStandardItem(self.browse_option)
        browse_item.setData(None, Qt.ItemDataRole.UserRole)
        self.recent_model.appendRow(browse_item)

        for file_path in files:
            item = QStandardItem(Path(file_path).name)
            item.setData(file_path, Qt.ItemDataRole.UserRole)
            item.setToolTip(file_path)
            self.recent_model.appendRow(item)

        if self.recent_model.rowCount() > 0:
            self.ui.listView.setCurrentIndex(self.recent_model.index(0, 0))

    def load_recent_files(self):
        files = self.settings.value("recent_files", [], type=list)
        files = [f for f in files if Path(f).exists()]
        self.settings.setValue("recent_files", files)
        self._populate_recent_model(files)

    def add_recent_file(self, file_path: str):
        files = self.settings.value("recent_files", [], type=list)
        if file_path in files:
            files.remove(file_path)
        files.insert(0, file_path)

        self.settings.setValue("recent_files", files)
        self._populate_recent_model(files)

    def _enter_project(self, file_path: str, conn: sqlite3.Connection, user: dict):
        if self.conn and self.conn is not conn:
            self.conn.close()
        self.conn = conn
        self.current_user = user
        self.has_unsaved_changes = False

        self.add_recent_file(file_path)
        self.ui.username.setText(user["username"])
        set_layout_hidden(self.ui.topbar, False)

        role_pages = {
            "Admin": self.ui.admin_page,
            "Expert": self.ui.expert_page,
            "Viewer": self.ui.viewer_page,
        }
        self.ui.stackedWidget.setCurrentWidget(role_pages.get(user["role"], self.ui.viewer_page))

        if user["role"] == "Admin":
            self.load_admin_data()
            self.ui.project_name.setText(Path(file_path).name)
        else:
            row = conn.execute("SELECT value FROM metadata WHERE key = 'goal'").fetchone()
            goal = row[0].strip() if row and row[0] else ""
            self.ui.project_name.setText(goal or Path(file_path).name)
            if user["role"] == "Expert":
                self.load_expert_data()
            else:
                self.load_viewer_data()

    def _confirm_save_or_discard(self) -> bool:
        if not self.conn or not self.has_unsaved_changes:
            return True

        if not self._check_expert_consistency_warnings():
            return False

        reply = QMessageBox.question(
            self,
            self.tr("Unsaved Changes"),
            self.tr("Do you want to save your changes?"),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )

        if reply == QMessageBox.StandardButton.Save:
            self.conn.commit()
            self.has_unsaved_changes = False
            return True
        if reply == QMessageBox.StandardButton.Discard:
            self.conn.rollback()
            self.has_unsaved_changes = False
            return True
        return False

    def new_file(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, self.tr("New Project"), "project.sqlite", self.tr("SQLite Database (*.sqlite *.db)")
        )
        if not file_path:
            return

        dialog = AuthDialog(self, is_setup=True)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        username, password = dialog.get_credentials()
        if not username:
            return

        conn, user = create_new_database(file_path, username, password)
        self._enter_project(file_path, conn, user)

    def open_file(self):
        indexes = self.ui.listView.selectedIndexes()
        selected_path = indexes[0].data(Qt.ItemDataRole.UserRole) if indexes else None

        if not selected_path:
            file_path, _ = QFileDialog.getOpenFileName(
                self, self.tr("Open Project"), "", self.tr("SQLite Database (*.sqlite *.db)")
            )
            if not file_path:
                return
        else:
            file_path = selected_path

        dialog = AuthDialog(self, is_setup=False)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        username, password = dialog.get_credentials()
        if not username:
            return

        conn = None
        try:
            conn = connect_db(file_path)
            user = authenticate_user(conn, username, password)
        except sqlite3.Error:
            if conn:
                conn.close()
            QMessageBox.critical(self, self.tr("Error"), self.tr("Invalid or corrupted project database."))
            return

        if not user:
            conn.close()
            QMessageBox.warning(self, self.tr("Access Denied"), self.tr("Invalid username or password."))
            return

        self._enter_project(file_path, conn, user)

    def log_out(self):
        if not self._confirm_save_or_discard():
            return

        if self.conn:
            self.conn.close()
            self.conn = None
        self.current_user = None
        self.has_unsaved_changes = False
        set_layout_hidden(self.ui.topbar, True)
        self.ui.stackedWidget.setCurrentWidget(self.ui.recent_page)

    def closeEvent(self, event: QCloseEvent):
        if not self._confirm_save_or_discard():
            event.ignore()
            return

        if self.conn:
            self.conn.close()
            self.conn = None
        event.accept()


def main():
    app = QApplication()

    locale = QLocale.system()
    if locale.language() == QLocale.Language.Russian:
        qt_translator = QTranslator(app)
        qt_translations_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        if qt_translator.load(locale, "qtbase", "_", qt_translations_path):
            app.installTranslator(qt_translator)

        app_translator = QTranslator(app)
        qm_path = Path(__file__).parent / "localization" / "ru_RU.qm"
        if app_translator.load(str(qm_path)):
            app.installTranslator(app_translator)

    window = MainWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()

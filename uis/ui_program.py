# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'programRpENiW.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QAbstractScrollArea, QAbstractSpinBox, QApplication,
    QComboBox, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QListView, QListWidget, QListWidgetItem,
    QMainWindow, QPushButton, QScrollArea, QSizePolicy,
    QSpacerItem, QSpinBox, QStackedWidget, QTableView,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        MainWindow.setMinimumSize(QSize(800, 600))
        font = QFont()
        font.setPointSize(10)
        MainWindow.setFont(font)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setSpacing(12)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(12, 12, 12, 12)
        self.topbar = QHBoxLayout()
        self.topbar.setSpacing(12)
        self.topbar.setObjectName(u"topbar")
        self.project_name = QLabel(self.centralwidget)
        self.project_name.setObjectName(u"project_name")
        font1 = QFont()
        font1.setPointSize(10)
        font1.setBold(True)
        self.project_name.setFont(font1)

        self.topbar.addWidget(self.project_name)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.topbar.addItem(self.horizontalSpacer_2)

        self.username = QLabel(self.centralwidget)
        self.username.setObjectName(u"username")

        self.topbar.addWidget(self.username)

        self.log_out_button = QPushButton(self.centralwidget)
        self.log_out_button.setObjectName(u"log_out_button")

        self.topbar.addWidget(self.log_out_button)


        self.verticalLayout.addLayout(self.topbar)

        self.stackedWidget = QStackedWidget(self.centralwidget)
        self.stackedWidget.setObjectName(u"stackedWidget")
        self.recent_page = QWidget()
        self.recent_page.setObjectName(u"recent_page")
        self.verticalLayout_2 = QVBoxLayout(self.recent_page)
        self.verticalLayout_2.setSpacing(12)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(200, 100, 200, 100)
        self.label = QLabel(self.recent_page)
        self.label.setObjectName(u"label")
        font2 = QFont()
        font2.setPointSize(16)
        self.label.setFont(font2)

        self.verticalLayout_2.addWidget(self.label)

        self.listView = QListView(self.recent_page)
        self.listView.setObjectName(u"listView")
        self.listView.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.verticalLayout_2.addWidget(self.listView)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setSpacing(12)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer_3)

        self.new_button = QPushButton(self.recent_page)
        self.new_button.setObjectName(u"new_button")

        self.horizontalLayout_2.addWidget(self.new_button)

        self.open_button = QPushButton(self.recent_page)
        self.open_button.setObjectName(u"open_button")

        self.horizontalLayout_2.addWidget(self.open_button)


        self.verticalLayout_2.addLayout(self.horizontalLayout_2)

        self.stackedWidget.addWidget(self.recent_page)
        self.admin_page = QWidget()
        self.admin_page.setObjectName(u"admin_page")
        self.verticalLayout_6 = QVBoxLayout(self.admin_page)
        self.verticalLayout_6.setSpacing(12)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.scrollArea = QScrollArea(self.admin_page)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.scrollArea.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.verticalLayout_3 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_3.setSpacing(12)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(6, 6, 6, 6)
        self.horizontalLayout_8 = QHBoxLayout()
        self.horizontalLayout_8.setSpacing(12)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.label_4 = QLabel(self.scrollAreaWidgetContents)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setFont(font2)

        self.horizontalLayout_8.addWidget(self.label_4)

        self.goal_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.goal_lineedit.setObjectName(u"goal_lineedit")

        self.horizontalLayout_8.addWidget(self.goal_lineedit)


        self.verticalLayout_3.addLayout(self.horizontalLayout_8)

        self.horizontalLayout_7 = QHBoxLayout()
        self.horizontalLayout_7.setSpacing(12)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.verticalLayout_4 = QVBoxLayout()
        self.verticalLayout_4.setSpacing(12)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.label_2 = QLabel(self.scrollAreaWidgetContents)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setFont(font2)

        self.verticalLayout_4.addWidget(self.label_2)

        self.criteria_listview = QTableView(self.scrollAreaWidgetContents)
        self.criteria_listview.setObjectName(u"criteria_listview")
        self.criteria_listview.setMinimumSize(QSize(0, 160))

        self.verticalLayout_4.addWidget(self.criteria_listview)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setSpacing(12)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.criterion_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.criterion_lineedit.setObjectName(u"criterion_lineedit")

        self.horizontalLayout_3.addWidget(self.criterion_lineedit)

        self.add_criterion_button = QPushButton(self.scrollAreaWidgetContents)
        self.add_criterion_button.setObjectName(u"add_criterion_button")

        self.horizontalLayout_3.addWidget(self.add_criterion_button)


        self.verticalLayout_4.addLayout(self.horizontalLayout_3)


        self.horizontalLayout_7.addLayout(self.verticalLayout_4)

        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setSpacing(12)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.label_3 = QLabel(self.scrollAreaWidgetContents)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setFont(font2)

        self.verticalLayout_5.addWidget(self.label_3)

        self.alternatives_listview = QTableView(self.scrollAreaWidgetContents)
        self.alternatives_listview.setObjectName(u"alternatives_listview")
        self.alternatives_listview.setMinimumSize(QSize(0, 160))

        self.verticalLayout_5.addWidget(self.alternatives_listview)

        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setSpacing(12)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.alternative_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.alternative_lineedit.setObjectName(u"alternative_lineedit")

        self.horizontalLayout_4.addWidget(self.alternative_lineedit)

        self.add_alternative_button = QPushButton(self.scrollAreaWidgetContents)
        self.add_alternative_button.setObjectName(u"add_alternative_button")

        self.horizontalLayout_4.addWidget(self.add_alternative_button)


        self.verticalLayout_5.addLayout(self.horizontalLayout_4)


        self.horizontalLayout_7.addLayout(self.verticalLayout_5)


        self.verticalLayout_3.addLayout(self.horizontalLayout_7)

        self.verticalLayout_7 = QVBoxLayout()
        self.verticalLayout_7.setSpacing(12)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.label_6 = QLabel(self.scrollAreaWidgetContents)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setFont(font2)

        self.verticalLayout_7.addWidget(self.label_6)

        self.user_tableview = QTableView(self.scrollAreaWidgetContents)
        self.user_tableview.setObjectName(u"user_tableview")
        self.user_tableview.setMinimumSize(QSize(0, 160))

        self.verticalLayout_7.addWidget(self.user_tableview)

        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setSpacing(12)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.username_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.username_lineedit.setObjectName(u"username_lineedit")
        self.username_lineedit.setMaxLength(20)

        self.horizontalLayout_6.addWidget(self.username_lineedit)

        self.role_combobox = QComboBox(self.scrollAreaWidgetContents)
        self.role_combobox.addItem("")
        self.role_combobox.addItem("")
        self.role_combobox.addItem("")
        self.role_combobox.setObjectName(u"role_combobox")

        self.horizontalLayout_6.addWidget(self.role_combobox)

        self.password_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.password_lineedit.setObjectName(u"password_lineedit")
        self.password_lineedit.setEchoMode(QLineEdit.EchoMode.Password)

        self.horizontalLayout_6.addWidget(self.password_lineedit)

        self.add_user_button = QPushButton(self.scrollAreaWidgetContents)
        self.add_user_button.setObjectName(u"add_user_button")

        self.horizontalLayout_6.addWidget(self.add_user_button)


        self.verticalLayout_7.addLayout(self.horizontalLayout_6)


        self.verticalLayout_3.addLayout(self.verticalLayout_7)

        self.verticalLayout_9 = QVBoxLayout()
        self.verticalLayout_9.setSpacing(12)
        self.verticalLayout_9.setObjectName(u"verticalLayout_9")
        self.label_5 = QLabel(self.scrollAreaWidgetContents)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setFont(font2)

        self.verticalLayout_9.addWidget(self.label_5)

        self.terms_tableview = QTableView(self.scrollAreaWidgetContents)
        self.terms_tableview.setObjectName(u"terms_tableview")
        self.terms_tableview.setMinimumSize(QSize(0, 200))

        self.verticalLayout_9.addWidget(self.terms_tableview)

        self.horizontalLayout_5 = QHBoxLayout()
        self.horizontalLayout_5.setSpacing(12)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.term_lineedit = QLineEdit(self.scrollAreaWidgetContents)
        self.term_lineedit.setObjectName(u"term_lineedit")

        self.horizontalLayout_5.addWidget(self.term_lineedit)

        self.label_8 = QLabel(self.scrollAreaWidgetContents)
        self.label_8.setObjectName(u"label_8")

        self.horizontalLayout_5.addWidget(self.label_8)

        self.l_spinbox = QSpinBox(self.scrollAreaWidgetContents)
        self.l_spinbox.setObjectName(u"l_spinbox")
        self.l_spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.l_spinbox.setMinimum(1)
        self.l_spinbox.setMaximum(9)

        self.horizontalLayout_5.addWidget(self.l_spinbox)

        self.label_9 = QLabel(self.scrollAreaWidgetContents)
        self.label_9.setObjectName(u"label_9")

        self.horizontalLayout_5.addWidget(self.label_9)

        self.m_spinbox = QSpinBox(self.scrollAreaWidgetContents)
        self.m_spinbox.setObjectName(u"m_spinbox")
        self.m_spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.m_spinbox.setMinimum(1)
        self.m_spinbox.setMaximum(9)

        self.horizontalLayout_5.addWidget(self.m_spinbox)

        self.label_10 = QLabel(self.scrollAreaWidgetContents)
        self.label_10.setObjectName(u"label_10")

        self.horizontalLayout_5.addWidget(self.label_10)

        self.u_spinbox = QSpinBox(self.scrollAreaWidgetContents)
        self.u_spinbox.setObjectName(u"u_spinbox")
        self.u_spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.u_spinbox.setMinimum(1)
        self.u_spinbox.setMaximum(9)

        self.horizontalLayout_5.addWidget(self.u_spinbox)

        self.add_term_button = QPushButton(self.scrollAreaWidgetContents)
        self.add_term_button.setObjectName(u"add_term_button")

        self.horizontalLayout_5.addWidget(self.add_term_button)


        self.verticalLayout_9.addLayout(self.horizontalLayout_5)


        self.verticalLayout_3.addLayout(self.verticalLayout_9)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.verticalLayout_6.addWidget(self.scrollArea)

        self.stackedWidget.addWidget(self.admin_page)
        self.expert_page = QWidget()
        self.expert_page.setObjectName(u"expert_page")
        self.horizontalLayout_13 = QHBoxLayout(self.expert_page)
        self.horizontalLayout_13.setSpacing(12)
        self.horizontalLayout_13.setObjectName(u"horizontalLayout_13")
        self.horizontalLayout_13.setContentsMargins(0, 0, 0, 0)
        self.expert_tab_list = QListWidget(self.expert_page)
        QListWidgetItem(self.expert_tab_list)
        self.expert_tab_list.setObjectName(u"expert_tab_list")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.expert_tab_list.sizePolicy().hasHeightForWidth())
        self.expert_tab_list.setSizePolicy(sizePolicy)

        self.horizontalLayout_13.addWidget(self.expert_tab_list)

        self.verticalLayout_11 = QVBoxLayout()
        self.verticalLayout_11.setSpacing(12)
        self.verticalLayout_11.setObjectName(u"verticalLayout_11")
        self.consistency_ratio = QLabel(self.expert_page)
        self.consistency_ratio.setObjectName(u"consistency_ratio")

        self.verticalLayout_11.addWidget(self.consistency_ratio)

        self.comparision_scroll_area = QScrollArea(self.expert_page)
        self.comparision_scroll_area.setObjectName(u"comparision_scroll_area")
        self.comparision_scroll_area.setWidgetResizable(True)
        self.comparision_scroll_area_contents = QWidget()
        self.comparision_scroll_area_contents.setObjectName(u"comparision_scroll_area_contents")
        self.verticalLayout_10 = QVBoxLayout(self.comparision_scroll_area_contents)
        self.verticalLayout_10.setSpacing(12)
        self.verticalLayout_10.setObjectName(u"verticalLayout_10")
        self.verticalLayout_10.setContentsMargins(0, 0, 0, 0)
        self.comparision_scroll_area.setWidget(self.comparision_scroll_area_contents)

        self.verticalLayout_11.addWidget(self.comparision_scroll_area)


        self.horizontalLayout_13.addLayout(self.verticalLayout_11)

        self.stackedWidget.addWidget(self.expert_page)
        self.viewer_page = QWidget()
        self.viewer_page.setObjectName(u"viewer_page")
        self.verticalLayout_14 = QVBoxLayout(self.viewer_page)
        self.verticalLayout_14.setSpacing(12)
        self.verticalLayout_14.setObjectName(u"verticalLayout_14")
        self.verticalLayout_14.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_11 = QHBoxLayout()
        self.horizontalLayout_11.setSpacing(12)
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.preferred_label = QLabel(self.viewer_page)
        self.preferred_label.setObjectName(u"preferred_label")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.preferred_label.sizePolicy().hasHeightForWidth())
        self.preferred_label.setSizePolicy(sizePolicy1)
        self.preferred_label.setFont(font2)
        self.preferred_label.setAlignment(Qt.AlignmentFlag.AlignBottom|Qt.AlignmentFlag.AlignLeft)

        self.horizontalLayout_11.addWidget(self.preferred_label)

        self.result = QLabel(self.viewer_page)
        self.result.setObjectName(u"result")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.result.sizePolicy().hasHeightForWidth())
        self.result.setSizePolicy(sizePolicy2)
        font3 = QFont()
        font3.setPointSize(12)
        self.result.setFont(font3)
        self.result.setAlignment(Qt.AlignmentFlag.AlignBottom|Qt.AlignmentFlag.AlignLeft)

        self.horizontalLayout_11.addWidget(self.result)


        self.verticalLayout_14.addLayout(self.horizontalLayout_11)

        self.horizontalLayout_12 = QHBoxLayout()
        self.horizontalLayout_12.setObjectName(u"horizontalLayout_12")
        self.verticalLayout_12 = QVBoxLayout()
        self.verticalLayout_12.setObjectName(u"verticalLayout_12")
        self.ranking_label = QLabel(self.viewer_page)
        self.ranking_label.setObjectName(u"ranking_label")
        self.ranking_label.setFont(font2)

        self.verticalLayout_12.addWidget(self.ranking_label)

        self.final_tableview = QTableView(self.viewer_page)
        self.final_tableview.setObjectName(u"final_tableview")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.final_tableview.sizePolicy().hasHeightForWidth())
        self.final_tableview.setSizePolicy(sizePolicy3)

        self.verticalLayout_12.addWidget(self.final_tableview)

        self.criteria_label = QLabel(self.viewer_page)
        self.criteria_label.setObjectName(u"criteria_label")
        self.criteria_label.setFont(font2)

        self.verticalLayout_12.addWidget(self.criteria_label)

        self.criteria_tableview = QTableView(self.viewer_page)
        self.criteria_tableview.setObjectName(u"criteria_tableview")
        sizePolicy3.setHeightForWidth(self.criteria_tableview.sizePolicy().hasHeightForWidth())
        self.criteria_tableview.setSizePolicy(sizePolicy3)

        self.verticalLayout_12.addWidget(self.criteria_tableview)


        self.horizontalLayout_12.addLayout(self.verticalLayout_12)

        self.verticalLayout_13 = QVBoxLayout()
        self.verticalLayout_13.setObjectName(u"verticalLayout_13")
        self.label_17 = QLabel(self.viewer_page)
        self.label_17.setObjectName(u"label_17")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.label_17.sizePolicy().hasHeightForWidth())
        self.label_17.setSizePolicy(sizePolicy4)
        self.label_17.setFont(font2)

        self.verticalLayout_13.addWidget(self.label_17)

        self.plot = QLabel(self.viewer_page)
        self.plot.setObjectName(u"plot")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.plot.sizePolicy().hasHeightForWidth())
        self.plot.setSizePolicy(sizePolicy5)

        self.verticalLayout_13.addWidget(self.plot)

        self.label_15 = QLabel(self.viewer_page)
        self.label_15.setObjectName(u"label_15")
        sizePolicy1.setHeightForWidth(self.label_15.sizePolicy().hasHeightForWidth())
        self.label_15.setSizePolicy(sizePolicy1)
        self.label_15.setFont(font2)

        self.verticalLayout_13.addWidget(self.label_15)

        self.hierarchy = QLabel(self.viewer_page)
        self.hierarchy.setObjectName(u"hierarchy")
        sizePolicy5.setHeightForWidth(self.hierarchy.sizePolicy().hasHeightForWidth())
        self.hierarchy.setSizePolicy(sizePolicy5)

        self.verticalLayout_13.addWidget(self.hierarchy)


        self.horizontalLayout_12.addLayout(self.verticalLayout_13)


        self.verticalLayout_14.addLayout(self.horizontalLayout_12)

        self.stackedWidget.addWidget(self.viewer_page)

        self.verticalLayout.addWidget(self.stackedWidget)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        self.stackedWidget.setCurrentIndex(0)
        self.open_button.setDefault(True)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MonoFuzzy", None))
        self.project_name.setText(QCoreApplication.translate("MainWindow", u"Project Name", None))
        self.username.setText(QCoreApplication.translate("MainWindow", u"username", None))
        self.log_out_button.setText(QCoreApplication.translate("MainWindow", u"Save and log out", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Recently opened", None))
        self.new_button.setText(QCoreApplication.translate("MainWindow", u"New", None))
        self.open_button.setText(QCoreApplication.translate("MainWindow", u"Open", None))
        self.label_4.setText(QCoreApplication.translate("MainWindow", u"Goal", None))
        self.goal_lineedit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"ex.: Find the best car", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Criteria", None))
        self.add_criterion_button.setText(QCoreApplication.translate("MainWindow", u"Add", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Alternatives", None))
        self.add_alternative_button.setText(QCoreApplication.translate("MainWindow", u"Add", None))
        self.label_6.setText(QCoreApplication.translate("MainWindow", u"Users", None))
        self.username_lineedit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Username (5-20 chars, latin, -, _, .))", None))
        self.role_combobox.setItemText(0, QCoreApplication.translate("MainWindow", u"Admin", None))
        self.role_combobox.setItemText(1, QCoreApplication.translate("MainWindow", u"Expert", None))
        self.role_combobox.setItemText(2, QCoreApplication.translate("MainWindow", u"Viewer", None))

        self.password_lineedit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Password", None))
        self.add_user_button.setText(QCoreApplication.translate("MainWindow", u"Add", None))
        self.label_5.setText(QCoreApplication.translate("MainWindow", u"Terms", None))
        self.term_lineedit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Term (ex.: is strongly more favored than)", None))
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"Min:", None))
        self.label_9.setText(QCoreApplication.translate("MainWindow", u"Mode:", None))
        self.label_10.setText(QCoreApplication.translate("MainWindow", u"Max:", None))
        self.add_term_button.setText(QCoreApplication.translate("MainWindow", u"Add", None))

        __sortingEnabled = self.expert_tab_list.isSortingEnabled()
        self.expert_tab_list.setSortingEnabled(False)
        ___qlistwidgetitem = self.expert_tab_list.item(0)
        ___qlistwidgetitem.setText(QCoreApplication.translate("MainWindow", u"Criteria", None))
        self.expert_tab_list.setSortingEnabled(__sortingEnabled)

        self.consistency_ratio.setText(QCoreApplication.translate("MainWindow", u"Consistency ratio: ", None))
        self.preferred_label.setText(QCoreApplication.translate("MainWindow", u"Preferred alternative", None))
        self.result.setText("")
        self.ranking_label.setText(QCoreApplication.translate("MainWindow", u"Final ranking", None))
        self.criteria_label.setText(QCoreApplication.translate("MainWindow", u"Criteria ranking", None))
        self.label_17.setText(QCoreApplication.translate("MainWindow", u"Score Visualization", None))
        self.plot.setText("")
        self.label_15.setText(QCoreApplication.translate("MainWindow", u"Hierarchy", None))
        self.hierarchy.setText("")
    # retranslateUi


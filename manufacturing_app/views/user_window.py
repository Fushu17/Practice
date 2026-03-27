
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QLabel,
                             QPushButton, QMessageBox, QHBoxLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database.db_manager import DatabaseManager
from models.user import User


class UserWindow(QMainWindow):


    def __init__(self, db_manager: DatabaseManager, current_user: User):
        super().__init__()
        self.db_manager = db_manager
        self.current_user = current_user
        self.is_fullscreen = False
        self.init_ui()

    def init_ui(self):

        self.setWindowTitle(f"Рабочий стол - {self.current_user.username}")
        self.setMinimumSize(600, 500)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        central_widget.setLayout(layout)


        top_panel = QHBoxLayout()
        top_panel.addStretch()


        self.fullscreen_btn = QPushButton("⛶ Полный экран")
        self.fullscreen_btn.setFixedSize(120, 30)
        self.fullscreen_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 5px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.fullscreen_btn.clicked.connect(self.toggle_fullscreen)
        top_panel.addWidget(self.fullscreen_btn)

        layout.addLayout(top_panel)


        title_label = QLabel("Система управления производством")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        layout.addWidget(title_label)


        info_label = QLabel(f"Вы вошли как: {self.current_user.username} (Пользователь)")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("padding: 8px; background-color: #e3f2fd; border-radius: 5px;")
        layout.addWidget(info_label)

        layout.addSpacing(20)


        separator = QLabel("Доступные функции:")
        separator.setFont(QFont("Arial", 14, QFont.Bold))
        separator.setAlignment(Qt.AlignLeft)
        layout.addWidget(separator)

        layout.addSpacing(10)


        functions = [
            "✓ Просмотр информации о продукции",
            "✓ Просмотр заказов",
            "✓ Просмотр спецификаций",
            "✓ Просмотр себестоимости продукции"
        ]

        for func in functions:
            func_label = QLabel(func)
            func_label.setFont(QFont("Arial", 12))
            func_label.setStyleSheet("padding: 5px;")
            layout.addWidget(func_label)

        layout.addStretch()


        logout_btn = QPushButton("Выйти из системы")
        logout_btn.setFont(QFont("Arial", 12))
        logout_btn.setMinimumHeight(40)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)

    def toggle_fullscreen(self):

        if self.is_fullscreen:
            self.showNormal()
            self.fullscreen_btn.setText("⛶ Полный экран")
            self.is_fullscreen = False
        else:
            self.showFullScreen()
            self.fullscreen_btn.setText("🗗 Обычный режим")
            self.is_fullscreen = True

    def keyPressEvent(self, event):

        if event.key() == Qt.Key_F11:
            self.toggle_fullscreen()
        elif event.key() == Qt.Key_Escape and self.is_fullscreen:
            self.toggle_fullscreen()
        super().keyPressEvent(event)

    def logout(self):

        reply = QMessageBox.question(
            self,
            "Подтверждение выхода",
            "Вы уверены, что хотите выйти из системы?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            from views.login_window import LoginWindow
            self.login_window = LoginWindow(self.db_manager)
            self.login_window.show()
            self.close()
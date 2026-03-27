
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database.db_manager import DatabaseManager
from widgets.puzzle_captcha import PuzzleCaptcha
from views.admin_window import AdminWindow
from views.user_window import UserWindow
import os


class LoginWindow(QMainWindow):


    def __init__(self, db_manager: DatabaseManager):
        super().__init__()
        self.db_manager = db_manager
        self.failed_attempts = 0
        self.is_fullscreen = False
        self.init_ui()

    def init_ui(self):

        self.setWindowTitle("Авторизация - Система управления производством")
        self.setMinimumSize(600, 650)


        central_widget = QWidget()
        self.setCentralWidget(central_widget)


        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        central_widget.setLayout(main_layout)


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

        main_layout.addLayout(top_panel)


        title_label = QLabel("Вход в систему")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(22)
        title_font.setBold(True)
        title_label.setFont(title_font)
        main_layout.addWidget(title_label)


        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                border: 1px solid #ccc;
                border-radius: 10px;
                padding: 20px;
                background-color: #f9f9f9;
            }
        """)
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)


        login_layout = QHBoxLayout()
        login_label = QLabel("Логин:")
        login_label.setMinimumWidth(100)
        login_label.setFont(QFont("Arial", 11))
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин")
        self.login_input.setFont(QFont("Arial", 11))
        login_layout.addWidget(login_label)
        login_layout.addWidget(self.login_input)
        form_layout.addLayout(login_layout)


        password_layout = QHBoxLayout()
        password_label = QLabel("Пароль:")
        password_label.setMinimumWidth(100)
        password_label.setFont(QFont("Arial", 11))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFont(QFont("Arial", 11))
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)

        form_frame.setLayout(form_layout)
        main_layout.addWidget(form_frame)


        captcha_label = QLabel("🔐 Подтверждение: соберите пазл")
        captcha_label.setAlignment(Qt.AlignCenter)
        captcha_label.setFont(QFont("Arial", 12, QFont.Bold))
        main_layout.addWidget(captcha_label)


        base_path = os.path.dirname(os.path.dirname(__file__))
        pieces_paths = {
            1: os.path.join(base_path, "captcha_pieces", "1.png"),
            2: os.path.join(base_path, "captcha_pieces", "2.png"),
            3: os.path.join(base_path, "captcha_pieces", "3.png"),
            4: os.path.join(base_path, "captcha_pieces", "4.png")
        }
        self.captcha = PuzzleCaptcha(pieces_paths)


        captcha_container = QHBoxLayout()
        captcha_container.addStretch()
        captcha_container.addWidget(self.captcha)
        captcha_container.addStretch()
        main_layout.addLayout(captcha_container)


        login_button = QPushButton("Войти")
        login_button.setFont(QFont("Arial", 13))
        login_button.setMinimumHeight(45)
        login_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        login_button.clicked.connect(self.handle_login)
        main_layout.addWidget(login_button)


        main_layout.addStretch()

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

    def handle_login(self):

        username = self.login_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                "Поля 'Логин' и 'Пароль' обязательны для заполнения",
                QMessageBox.Ok
            )
            return

        if not self.captcha.check_solution():
            QMessageBox.warning(
                self,
                "Ошибка проверки",
                "Пазл собран неверно. Пожалуйста, нажмите на фрагменты в правильном порядке:\n"
                "1 → 2 → 3 → 4 (слева направо, сверху вниз)",
                QMessageBox.Ok
            )
            return

        success, message, user = self.db_manager.authenticate(username, password)

        if success:
            QMessageBox.information(
                self,
                "Успешная авторизация",
                message,
                QMessageBox.Ok
            )
            self.open_main_window(user)
        else:
            QMessageBox.critical(
                self,
                "Ошибка авторизации",
                message,
                QMessageBox.Ok
            )

    def open_main_window(self, user):

        try:
            if user.is_admin():
                self.admin_window = AdminWindow(self.db_manager, user)
                self.admin_window.show()
            else:
                self.user_window = UserWindow(self.db_manager, user)
                self.user_window.show()

            self.close()
        except Exception as e:
            print(f"Ошибка при открытии окна: {e}")
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Не удалось открыть окно: {e}",
                QMessageBox.Ok
            )

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                             QDialog, QFormLayout, QLineEdit, QComboBox,
                             QMessageBox, QHeaderView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database.db_manager import DatabaseManager
from models.user import User


class UserManagementDialog(QDialog):


    def __init__(self, db_manager: DatabaseManager, user: User = None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user = user
        self.init_ui()

    def init_ui(self):

        if self.user:
            self.setWindowTitle(f"Редактирование пользователя: {self.user.username}")
        else:
            self.setWindowTitle("Добавление нового пользователя")

        self.setMinimumSize(400, 350)

        layout = QFormLayout()
        layout.setSpacing(12)

        self.username_input = QLineEdit()
        if self.user:
            self.username_input.setText(self.user.username)
        layout.addRow("Логин:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addRow("Пароль:", self.password_input)

        self.role_combo = QComboBox()
        self.role_combo.addItems(["Пользователь", "Администратор"])
        if self.user:
            index = 0 if self.user.role == "Пользователь" else 1
            self.role_combo.setCurrentIndex(index)
        layout.addRow("Роль:", self.role_combo)

        if self.user:
            self.blocked_combo = QComboBox()
            self.blocked_combo.addItems(["Активен", "Заблокирован"])
            self.blocked_combo.setCurrentIndex(0 if not self.user.is_blocked else 1)
            layout.addRow("Статус:", self.blocked_combo)

            attempts_label = QLabel(f"Неудачных попыток: {self.user.failed_attempts}")
            attempts_label.setStyleSheet("color: #666; font-size: 10px;")
            layout.addRow("", attempts_label)

        buttons_layout = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save_user)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        layout.addRow(buttons_layout)

        self.setLayout(layout)

    def save_user(self):

        username = self.username_input.text().strip()
        password = self.password_input.text()
        role = self.role_combo.currentText()

        if not username:
            QMessageBox.warning(self, "Ошибка", "Логин обязателен для заполнения")
            return

        if not password and not self.user:
            QMessageBox.warning(self, "Ошибка", "Пароль обязателен для заполнения")
            return

        if self.user:
            updates = {}
            if username != self.user.username:
                updates['username'] = username
            if password:
                updates['password'] = password
            if role != self.user.role:
                updates['role'] = role
            if hasattr(self, 'blocked_combo'):
                is_blocked = self.blocked_combo.currentIndex() == 1
                if is_blocked != self.user.is_blocked:
                    updates['is_blocked'] = is_blocked

            if updates:
                success, message = self.db_manager.update_user(self.user.id, **updates)
            else:
                success, message = True, "Нет изменений"
        else:
            success, message = self.db_manager.add_user(username, password, role)

        if success:
            QMessageBox.information(self, "Успех", message)
            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка", message)


class AdminWindow(QMainWindow):


    def __init__(self, db_manager: DatabaseManager, current_user: User):
        super().__init__()
        self.db_manager = db_manager
        self.current_user = current_user
        self.is_fullscreen = False
        self.init_ui()
        self.load_users()

    def init_ui(self):

        self.setWindowTitle(f"Панель администратора - {self.current_user.username}")
        self.setMinimumSize(900, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        central_widget.setLayout(layout)


        top_panel = QHBoxLayout()


        title_label = QLabel("Управление пользователями")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        top_panel.addWidget(title_label)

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


        info_label = QLabel(f"Вы вошли как: {self.current_user.username} (Администратор)")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("padding: 5px; background-color: #e3f2fd; border-radius: 5px;")
        layout.addWidget(info_label)


        add_btn = QPushButton("+ Добавить пользователя")
        add_btn.setFont(QFont("Arial", 11))
        add_btn.setMinimumHeight(35)
        add_btn.clicked.connect(self.add_user)
        layout.addWidget(add_btn)


        self.user_table = QTableWidget()
        self.user_table.setColumnCount(6)
        self.user_table.setHorizontalHeaderLabels(["ID", "Логин", "Роль", "Статус", "Попытки", "Действия"])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.user_table.setAlternatingRowColors(True)
        layout.addWidget(self.user_table)


        logout_btn = QPushButton("Выйти из системы")
        logout_btn.setFont(QFont("Arial", 11))
        logout_btn.setMinimumHeight(35)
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

    def load_users(self):

        users = self.db_manager.get_all_users()
        self.user_table.setRowCount(len(users))

        for row, user in enumerate(users):
            self.user_table.setItem(row, 0, QTableWidgetItem(str(user.id)))

            username_item = QTableWidgetItem(user.username)
            if user.is_blocked:
                username_item.setForeground(Qt.red)
                username_item.setToolTip("Пользователь заблокирован")
            self.user_table.setItem(row, 1, username_item)

            role_item = QTableWidgetItem(user.role)
            if user.is_admin():
                role_item.setForeground(Qt.blue)
            self.user_table.setItem(row, 2, role_item)

            if user.is_blocked:
                status = "🔒 Заблокирован"
                status_color = Qt.red
            else:
                status = "✅ Активен"
                status_color = Qt.green
            status_item = QTableWidgetItem(status)
            status_item.setForeground(status_color)
            self.user_table.setItem(row, 3, status_item)

            attempts_item = QTableWidgetItem(str(user.failed_attempts))
            if user.failed_attempts >= 3:
                attempts_item.setForeground(Qt.red)
                attempts_item.setToolTip("Пользователь был заблокирован из-за превышения попыток")
            self.user_table.setItem(row, 4, attempts_item)

            widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(5, 0, 5, 0)

            edit_btn = QPushButton("✏️")
            edit_btn.setToolTip("Редактировать")
            edit_btn.clicked.connect(lambda checked, u=user: self.edit_user(u))

            delete_btn = QPushButton("🗑️")
            delete_btn.setToolTip("Удалить")
            delete_btn.clicked.connect(lambda checked, u=user: self.delete_user(u))

            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)

            if user.is_blocked:
                unblock_btn = QPushButton("🔓")
                unblock_btn.setToolTip("Разблокировать")
                unblock_btn.setStyleSheet("background-color: #4CAF50; color: white;")
                unblock_btn.clicked.connect(lambda checked, u=user: self.unblock_user(u))
                actions_layout.addWidget(unblock_btn)

            widget.setLayout(actions_layout)
            self.user_table.setCellWidget(row, 5, widget)

    def add_user(self):

        dialog = UserManagementDialog(self.db_manager)
        if dialog.exec_():
            self.load_users()
            QMessageBox.information(self, "Успех", "Пользователь успешно добавлен")

    def edit_user(self, user: User):

        dialog = UserManagementDialog(self.db_manager, user, self)
        if dialog.exec_():
            self.load_users()
            QMessageBox.information(self, "Успех", "Данные пользователя обновлены")

    def delete_user(self, user: User):

        if user.username == 'admin':
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить главного администратора")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Вы уверены, что хотите удалить пользователя '{user.username}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success, message = self.db_manager.delete_user(user.id)
            if success:
                self.load_users()
                QMessageBox.information(self, "Успех", message)
            else:
                QMessageBox.critical(self, "Ошибка", message)

    def unblock_user(self, user: User):

        success, message = self.db_manager.unblock_user(user.id)
        if success:
            self.load_users()
            QMessageBox.information(self, "Успех", f"Пользователь '{user.username}' разблокирован")
        else:
            QMessageBox.critical(self, "Ошибка", message)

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
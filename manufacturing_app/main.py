
import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from database.db_manager import DatabaseManager
from views.login_window import LoginWindow


def main():


    app = QApplication(sys.argv)
    app.setApplicationName("Система управления производством")


    DB_CONFIG = {
        'host': 'localhost',
        'port': 1234,
        'database': 'manufacturing_db',
        'user': 'postgres',
        'password': '1234'
    }

    db_manager = DatabaseManager(**DB_CONFIG)

    if not db_manager.connect():
        error_msg = (
            "Не удалось подключиться к базе данных PostgreSQL.\n\n"
            f"Параметры подключения:\n"
            f"Хост: {DB_CONFIG['host']}\n"
            f"Порт: {DB_CONFIG['port']}\n"
            f"База данных: {DB_CONFIG['database']}\n"
            f"Пользователь: {DB_CONFIG['user']}\n\n"
            "Проверьте, что:\n"
            "1. PostgreSQL запущен\n"
            "2. Параметры подключения верны\n"
            "3. База данных существует"
        )
        QMessageBox.critical(None, "Ошибка подключения", error_msg, QMessageBox.Ok)
        return 1

    if not db_manager.create_tables():
        QMessageBox.critical(
            None,
            "Ошибка",
            "Не удалось создать таблицы в базе данных",
            QMessageBox.Ok
        )
        return 1

    login_window = LoginWindow(db_manager)
    login_window.show()

    exit_code = app.exec_()

    db_manager.disconnect()

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
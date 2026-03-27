
import psycopg2
from psycopg2 import extras
from typing import Optional, List
from models.user import User


class DatabaseManager:


    def __init__(self, host='localhost', port=1234, database='manufacturing_db',
                 user='postgres', password='1234'):

        self.conn_params = {
            'host': host,
            'port': port,
            'dbname': database,
            'user': user,
            'password': password
        }
        self.connection = None
        self.cursor = None

    def connect(self):

        try:
            self.connection = psycopg2.connect(
                **self.conn_params,
                client_encoding='UTF8'
            )
            self.cursor = self.connection.cursor(cursor_factory=extras.RealDictCursor)
            self.cursor.execute("SET client_encoding = 'UTF8'")
            return True
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            return False

    def disconnect(self):

        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def create_tables(self):

        try:
            sql_script = """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL CHECK (role IN ('Администратор', 'Пользователь')),
                is_blocked BOOLEAN DEFAULT FALSE,
                failed_attempts INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            INSERT INTO users (username, password_hash, role, is_blocked, failed_attempts) 
            VALUES ('admin', 'admin123', 'Администратор', FALSE, 0)
            ON CONFLICT (username) DO NOTHING;

            INSERT INTO users (username, password_hash, role, is_blocked, failed_attempts) 
            VALUES ('user', 'user123', 'Пользователь', FALSE, 0)
            ON CONFLICT (username) DO NOTHING;
            """
            self.cursor.execute(sql_script)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка создания таблиц: {e}")
            self.connection.rollback()
            return False

    def get_user_by_username(self, username: str) -> Optional[User]:

        try:
            self.cursor.execute(
                "SELECT * FROM users WHERE username = %s",
                (username,)
            )
            row = self.cursor.fetchone()
            if row:
                return User(
                    id=row['id'],
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=row['role'],
                    is_blocked=row['is_blocked'],
                    failed_attempts=row['failed_attempts'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at']
                )
            return None
        except Exception as e:
            print(f"Ошибка получения пользователя: {e}")
            return None

    def get_user_by_id(self, user_id: int) -> Optional[User]:

        try:
            self.cursor.execute(
                "SELECT * FROM users WHERE id = %s",
                (user_id,)
            )
            row = self.cursor.fetchone()
            if row:
                return User(
                    id=row['id'],
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=row['role'],
                    is_blocked=row['is_blocked'],
                    failed_attempts=row['failed_attempts'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at']
                )
            return None
        except Exception as e:
            print(f"Ошибка получения пользователя: {e}")
            return None

    def authenticate(self, username: str, password: str) -> tuple[bool, str, Optional[User]]:

        user = self.get_user_by_username(username)

        if not user:
            return False, "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные", None


        if user.is_blocked:
            return False, "Вы заблокированы. Обратитесь к администратору", None

        if user.password_hash == password:

            self.reset_failed_attempts(user.id)
            return True, "Вы успешно авторизовались", user
        else:

            self.increment_failed_attempts(user.id)

            updated_user = self.get_user_by_id(user.id)
            if updated_user and updated_user.is_blocked:
                return False, "Вы заблокированы. Обратитесь к администратору", None
            return False, "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные", None

    def increment_failed_attempts(self, user_id: int):

        try:

            self.cursor.execute(
                "UPDATE users SET failed_attempts = failed_attempts + 1, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (user_id,)
            )
            self.connection.commit()


            self.cursor.execute(
                "SELECT failed_attempts FROM users WHERE id = %s",
                (user_id,)
            )
            result = self.cursor.fetchone()
            if result and result['failed_attempts'] >= 3:
                self.block_user(user_id)
        except Exception as e:
            print(f"Ошибка увеличения счетчика попыток: {e}")
            self.connection.rollback()

    def reset_failed_attempts(self, user_id: int):

        try:
            self.cursor.execute(
                "UPDATE users SET failed_attempts = 0, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (user_id,)
            )
            self.connection.commit()
        except Exception as e:
            print(f"Ошибка сброса счетчика попыток: {e}")
            self.connection.rollback()

    def block_user(self, user_id: int) -> tuple[bool, str]:

        try:
            self.cursor.execute(
                "UPDATE users SET is_blocked = TRUE, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (user_id,)
            )
            self.connection.commit()
            if self.cursor.rowcount > 0:
                return True, "Пользователь заблокирован"
            return False, "Пользователь не найден"
        except Exception as e:
            print(f"Ошибка блокировки пользователя: {e}")
            self.connection.rollback()
            return False, f"Ошибка при блокировке: {e}"

    def unblock_user(self, user_id: int) -> tuple[bool, str]:

        try:
            self.cursor.execute(
                "UPDATE users SET is_blocked = FALSE, failed_attempts = 0, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (user_id,)
            )
            self.connection.commit()
            if self.cursor.rowcount > 0:
                return True, "Пользователь разблокирован"
            return False, "Пользователь не найден"
        except Exception as e:
            print(f"Ошибка разблокировки пользователя: {e}")
            self.connection.rollback()
            return False, f"Ошибка при разблокировке: {e}"

    def get_all_users(self) -> List[User]:

        try:
            self.cursor.execute("SELECT * FROM users ORDER BY id")
            rows = self.cursor.fetchall()
            users = []
            for row in rows:
                users.append(User(
                    id=row['id'],
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=row['role'],
                    is_blocked=row['is_blocked'],
                    failed_attempts=row['failed_attempts'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at']
                ))
            return users
        except Exception as e:
            print(f"Ошибка получения списка пользователей: {e}")
            return []

    def add_user(self, username: str, password: str, role: str) -> tuple[bool, str]:

        try:
            existing = self.get_user_by_username(username)
            if existing:
                return False, f"Пользователь с логином '{username}' уже существует"

            self.cursor.execute(
                "INSERT INTO users (username, password_hash, role, is_blocked, failed_attempts) VALUES (%s, %s, %s, FALSE, 0)",
                (username, password, role)
            )
            self.connection.commit()
            return True, "Пользователь успешно добавлен"
        except Exception as e:
            print(f"Ошибка добавления пользователя: {e}")
            self.connection.rollback()
            return False, f"Ошибка при добавлении пользователя: {e}"

    def update_user(self, user_id: int, username: str = None, password: str = None,
                    role: str = None, is_blocked: bool = None) -> tuple[bool, str]:

        try:
            updates = []
            params = []

            if username is not None:
                updates.append("username = %s")
                params.append(username)
            if password is not None:
                updates.append("password_hash = %s")
                params.append(password)
            if role is not None:
                updates.append("role = %s")
                params.append(role)
            if is_blocked is not None:
                updates.append("is_blocked = %s")
                params.append(is_blocked)

                if not is_blocked:
                    updates.append("failed_attempts = 0")

            if updates:
                updates.append("updated_at = CURRENT_TIMESTAMP")
                params.append(user_id)
                query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
                self.cursor.execute(query, params)
                self.connection.commit()
                return True, "Данные пользователя обновлены"
            return False, "Нет данных для обновления"
        except Exception as e:
            print(f"Ошибка обновления пользователя: {e}")
            self.connection.rollback()
            return False, f"Ошибка при обновлении: {e}"

    def delete_user(self, user_id: int) -> tuple[bool, str]:

        try:
            self.cursor.execute(
                "DELETE FROM users WHERE id = %s AND username NOT IN ('admin')",
                (user_id,)
            )
            self.connection.commit()
            if self.cursor.rowcount > 0:
                return True, "Пользователь удален"
            return False, "Не удалось удалить пользователя (возможно, это администратор)"
        except Exception as e:
            print(f"Ошибка удаления пользователя: {e}")
            self.connection.rollback()
            return False, f"Ошибка при удалении: {e}"
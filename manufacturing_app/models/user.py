

from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:

    id: int
    username: str
    password_hash: str
    role: str
    is_blocked: bool = False
    failed_attempts: int = 0
    created_at: datetime = None
    updated_at: datetime = None

    def is_admin(self) -> bool:

        return self.role == 'Администратор'

    def is_user(self) -> bool:

        return self.role == 'Пользователь'

    def is_blocked_status(self) -> bool:

        return self.is_blocked

    def get_failed_attempts(self) -> int:

        return self.failed_attempts
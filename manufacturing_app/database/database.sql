-- Создание таблицы пользователей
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

-- Создание индекса для быстрого поиска по логину
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- Добавление тестового администратора (пароль: admin123)
INSERT INTO users (username, password_hash, role, is_blocked)
VALUES ('admin', 'admin123', 'Администратор', FALSE)
ON CONFLICT (username) DO NOTHING;

-- Добавление тестового пользователя (пароль: user123)
INSERT INTO users (username, password_hash, role, is_blocked)
VALUES ('user', 'user123', 'Пользователь', FALSE)
ON CONFLICT (username) DO NOTHING;
"""Сховище користувачів у пам'яті процесу — без моделей і бази даних.

Дані живуть, поки працює сервер: після перезапуску користувачів потрібно
реєструвати заново. Паролі зберігаються лише у вигляді хешів (PBKDF2).
"""
import threading

from django.contrib.auth.hashers import check_password, make_password

_lock = threading.Lock()
_users = {}  # ключ — логін у нижньому регістрі, значення — словник користувача


def _key(username):
    return username.strip().lower()


def exists(username):
    return _key(username) in _users


def email_taken(email):
    email = email.strip().lower()
    return any(user["email"] == email for user in _users.values())


def get(username):
    return _users.get(_key(username))


def create(username, email, password):
    """Створює користувача. Піднімає ValueError, якщо логін або email зайняті."""
    with _lock:
        if exists(username) or email_taken(email):
            raise ValueError("Користувач уже існує")
        user = {
            "username": username.strip(),
            "email": email.strip().lower(),
            "password": make_password(password),
        }
        _users[_key(username)] = user
        return user


def authenticate(username, password):
    user = get(username)
    if user and check_password(password, user["password"]):
        return user
    return None


def count():
    return len(_users)


def clear():
    """Очищає сховище (використовується в тестах)."""
    with _lock:
        _users.clear()

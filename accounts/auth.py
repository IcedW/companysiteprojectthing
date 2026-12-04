"""Допоміжні функції для роботи з сесією (логін зберігається в підписаному cookie)."""
from functools import wraps
from urllib.parse import quote

from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from . import store

SESSION_KEY = "username"


def current_user(request):
    """Логін поточного користувача або None.

    Cookie з логіном ігнорується, якщо такого користувача вже немає в пам'яті
    (наприклад, після перезапуску сервера).
    """
    session = getattr(request, "session", None)
    if session is None:
        return None
    username = session.get(SESSION_KEY)
    user = store.get(username) if username else None
    return user["username"] if user else None


def log_in(request, user):
    request.session.cycle_key()
    request.session[SESSION_KEY] = user["username"]


def log_out(request):
    request.session.flush()


def safe_next(request, default="home"):
    candidate = request.POST.get("next") or request.GET.get("next") or ""
    if candidate and url_has_allowed_host_and_scheme(candidate, allowed_hosts={request.get_host()}):
        return candidate
    return reverse(default)


def login_required(view):
    """Перенаправляє неавторизованого користувача на сторінку входу."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if current_user(request) is None:
            return redirect(f"{reverse('accounts:login')}?next={quote(request.get_full_path())}")
        return view(request, *args, **kwargs)
    return wrapper

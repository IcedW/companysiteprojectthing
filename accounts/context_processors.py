from .auth import current_user


def user(request):
    """Додає в усі шаблони логін поточного користувача (для привітання в шапці)."""
    return {"current_user": current_user(request)}

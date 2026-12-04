class AnonymousUser:
    """Мінімальний «анонімний користувач» для DRF.

    У проєкті не підключено django.contrib.auth, тому вбудований AnonymousUser
    недоступний. Цей клас задається в REST_FRAMEWORK["UNAUTHENTICATED_USER"].
    """

    is_authenticated = False
    is_anonymous = True
    is_active = False
    is_staff = False
    pk = None
    id = None
    username = ""

    def __str__(self):
        return "AnonymousUser"

    def get_username(self):
        return ""

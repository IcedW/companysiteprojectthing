from django import forms
from django.core.validators import RegexValidator

from . import store

USERNAME_VALIDATOR = RegexValidator(
    r"^[\w.-]+$", "Логін може містити літери, цифри, крапку, дефіс і підкреслення."
)


class RegisterForm(forms.Form):
    username = forms.CharField(
        label="Логін", min_length=3, max_length=30, validators=[USERNAME_VALIDATOR],
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}),
    )
    email = forms.EmailField(
        label="Email", widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    password1 = forms.CharField(
        label="Пароль", help_text="Щонайменше 8 символів, не лише цифри.",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Підтвердження пароля",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if store.exists(username):
            raise forms.ValidationError("Цей логін уже зайнято.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if store.email_taken(email):
            raise forms.ValidationError("Користувач з таким email уже зареєстрований.")
        return email

    def clean_password1(self):
        password = self.cleaned_data["password1"]
        if len(password) < 8:
            raise forms.ValidationError("Пароль занадто короткий: потрібно щонайменше 8 символів.")
        if password.isdigit():
            raise forms.ValidationError("Пароль не може складатися лише з цифр.")
        return password

    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Паролі не збігаються.")
        if p1 and data.get("username") and p1.lower() == data["username"].lower():
            self.add_error("password1", "Пароль не повинен збігатися з логіном.")
        return data


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Логін",
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}),
    )
    password = forms.CharField(
        label="Пароль", widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    user = None

    def clean(self):
        data = super().clean()
        if data.get("username") and data.get("password"):
            self.user = store.authenticate(data["username"], data["password"])
            if self.user is None:
                raise forms.ValidationError("Невірний логін або пароль.")
        return data

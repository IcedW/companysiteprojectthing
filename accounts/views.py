from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from . import store
from .auth import current_user, log_in, log_out, safe_next
from .forms import LoginForm, RegisterForm


def register(request):
    """Реєстрація: логін, email, пароль з підтвердженням. Після успіху — одразу вхід."""
    if current_user(request):
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            user = store.create(form.cleaned_data["username"], form.cleaned_data["email"],
                                form.cleaned_data["password1"])
        except ValueError:  # хтось встиг зареєструватися з таким самим логіном/email
            form.add_error(None, "Логін або email щойно зайняли. Спробуйте інші.")
        else:
            log_in(request, user)
            return redirect(safe_next(request))
    return render(request, "accounts/register.html",
                  {"form": form, "next": request.POST.get("next") or request.GET.get("next", "")})


def login_view(request):
    if current_user(request):
        return redirect("home")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        log_in(request, form.user)
        return redirect(safe_next(request))
    return render(request, "accounts/login.html",
                  {"form": form, "next": request.POST.get("next") or request.GET.get("next", "")})


@require_POST
def logout_view(request):
    log_out(request)
    return redirect("accounts:login")

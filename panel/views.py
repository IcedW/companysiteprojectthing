import json
from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.db.models import ProtectedError
from django.forms.models import model_to_dict
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from company_site.models import Complaint

from .config import ENTITIES

COOKIE = "panel_auth"
SALT = "panel.auth"
MAX_AGE = 8 * 60 * 60  # вхід діє 8 годин


# ---------- простий вхід за паролем (settings.PANEL_PASSWORD) ----------
def _is_authed(request):
    return request.get_signed_cookie(COOKIE, default=None, salt=SALT, max_age=MAX_AGE) == "1"


def panel_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not _is_authed(request):
            return redirect(f"{reverse('panel:login')}?next={quote(request.get_full_path())}")
        return view(request, *args, **kwargs)
    return wrapper


def login_view(request):
    error = ""
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if request.method == "POST":
        password = settings.PANEL_PASSWORD
        if password and constant_time_compare(request.POST.get("password", ""), password):
            safe = url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()})
            response = redirect(next_url if safe and next_url else "panel:dashboard")
            response.set_signed_cookie(COOKIE, "1", salt=SALT, max_age=MAX_AGE, httponly=True, samesite="Lax")
            return response
        error = "Невірний пароль."
    return render(request, "panel/login.html", {"error": error, "next": next_url})


@require_POST
def logout_view(request):
    response = redirect("panel:login")
    response.delete_cookie(COOKIE)
    return response


# ---------- допоміжні функції ----------
def _nav():
    """Вкладки панелі з кількістю записів (для шапки)."""
    return [{"slug": e.slug, "title": e.title, "count": e.model.objects.count()} for e in ENTITIES.values()]


def _form_errors(form):
    parts = []
    for name, errors in form.errors.items():
        label = form.fields[name].label if name in form.fields else "Форма"
        parts.append(f"{label}: {'; '.join(errors)}")
    return " | ".join(parts)


def _get_object(cfg, raw_id):
    try:
        return cfg.model.objects.get(pk=raw_id)
    except (cfg.model.DoesNotExist, ValueError, TypeError):
        raise Http404("Запис не знайдено")


def _row(cfg, obj):
    """Рядок таблиці: клітинки + JSON зі значеннями полів для вікна редагування."""
    form = cfg.form(prefix="edit")
    values = model_to_dict(obj, fields=list(form.fields))
    return {
        "obj": obj,
        "cells": [getter(obj) for _, getter in cfg.columns],
        "json": json.dumps(values, ensure_ascii=False, default=str),
    }


# ---------- сторінки ----------
@panel_required
def dashboard(request):
    cards = [{"cfg": e, "count": e.model.objects.count()} for e in ENTITIES.values()]
    latest = Complaint.objects.select_related("product")[:5]
    return render(request, "panel/dashboard.html", {"panel_nav": _nav(), "active": "dashboard", "cards": cards, "latest": latest})


@panel_required
def entity_view(request, entity):
    """Одна сторінка на сутність: форма створення, таблиця, вікно редагування, видалення."""
    cfg = ENTITIES.get(entity)
    if cfg is None:
        raise Http404("Невідома сутність")

    create_form = cfg.form()
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create":
            create_form = cfg.form(request.POST)
            if create_form.is_valid():
                obj = create_form.save()
                messages.success(request, f"Створено: «{obj}».")
                return redirect("panel:entity", entity=cfg.slug)
            messages.error(request, "Не вдалося створити запис — перевірте поля форми.")
            # без redirect: показуємо форму з помилками біля полів

        elif action == "update":
            obj = _get_object(cfg, request.POST.get("object_id"))
            form = cfg.form(request.POST, instance=obj, prefix="edit")
            if form.is_valid():
                form.save()
                messages.success(request, f"Зміни збережено: «{obj}».")
            else:
                messages.error(request, "Не збережено — " + _form_errors(form))
            return redirect("panel:entity", entity=cfg.slug)

        elif action == "delete":
            obj = _get_object(cfg, request.POST.get("object_id"))
            label = str(obj)
            try:
                obj.delete()
                messages.success(request, f"Видалено: «{label}».")
            except ProtectedError:
                messages.error(request, f"Не можна видалити «{label}»: до нього прив’язані інші записи.")
            return redirect("panel:entity", entity=cfg.slug)

        else:
            messages.error(request, "Невідома дія.")
            return redirect("panel:entity", entity=cfg.slug)

    rows = [_row(cfg, obj) for obj in cfg.queryset().order_by("-pk")]
    return render(request, "panel/entity.html", {
        "panel_nav": _nav(), "cfg": cfg, "rows": rows,
        "create_form": create_form, "edit_form": cfg.form(prefix="edit"),
    })

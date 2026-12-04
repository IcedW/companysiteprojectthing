from django.http import HttpResponsePermanentRedirect, JsonResponse
from django.shortcuts import render
from django.urls import Resolver404, resolve

from accounts.auth import login_required
from catalog.models import Product
from news.data import NEWS

from .content import (ABOUT_PAGES, CONTACT_COUNTRIES, DEPARTMENTS, PEOPLE, STATS)


def _team_summary():
    """Словник про команду: містить список об'єктів Person та окремих людей."""
    return {
        "people": PEOPLE,
        "leader": PEOPLE[0],
        "veteran": max(PEOPLE, key=lambda p: p.tenure),
        "newest": min(PEOPLE, key=lambda p: p.tenure),
        "average_tenure": round(sum(p.tenure for p in PEOPLE) / len(PEOPLE), 1),
    }


@login_required  # головна доступна лише авторизованим користувачам
def home(request):
    products = Product.objects.select_related("category")
    premium = products.filter(price__gt=Product.PREMIUM_FROM).order_by("-price", "pk")
    context = {
        "stats": STATS,
        # складний словник: колекції об'єктів моделі Product із бази даних
        "showcase": {
            "popular": list(products.order_by("pk")[:6]),
            "on_sale": list(products.filter(discount__gt=0).order_by("-discount", "pk")[:3]),
            "premium": list(premium[:3]),
            "premium_total": premium.count(),
        },
        "latest_news": NEWS[:3],
    }
    return render(request, "home.html", context)


# ---------- Керівництво ----------
def management(request):
    return render(request, "management.html", {"team": _team_summary()})


def person(request, slug):
    """/management/kovalenko ..."""
    found = next((p for p in PEOPLE if p.slug == slug), None)
    if found is None:
        return management(request)
    context = {
        "person": found,
        "colleagues": [p for p in PEOPLE if p.slug != slug],
        "team": _team_summary(),
    }
    return render(request, "person.html", context)


# ---------- Про компанію ----------
def about(request):
    return render(request, "about.html", {"stats": STATS, "pages": ABOUT_PAGES})


def about_page(request, slug):
    """/about/history, /about/mission, /about/values"""
    index = next((i for i, p in enumerate(ABOUT_PAGES) if p["slug"] == slug), None)
    if index is None:
        return about(request)
    prev_page = ABOUT_PAGES[index - 1] if index > 0 else None
    next_page = ABOUT_PAGES[index + 1] if index < len(ABOUT_PAGES) - 1 else None
    return render(request, "about_page.html",
                  {"page": ABOUT_PAGES[index], "pages": ABOUT_PAGES, "prev": prev_page, "next": next_page})


# ---------- Контакти ----------
def contacts(request):
    return render(request, "contacts.html",
                  {"countries": CONTACT_COUNTRIES, "departments": DEPARTMENTS})


def contacts_country(request, country):
    """/contacts/ukraine, /contacts/france, /contacts/austria"""
    found = next((c for c in CONTACT_COUNTRIES if c["slug"] == country), None)
    if found is None:
        return contacts(request)
    return render(request, "contact_country.html", {"country": found, "countries": CONTACT_COUNTRIES})


# ---------- Неіснуючі адреси ----------
def not_found(request, exception=None):
    """Власна сторінка 404 (також використовується як handler404)."""
    return render(request, "404.html", status=404)


def unknown(request):
    """Останній маршрут: адреса не належить жодному розділу.

    Якщо не вистачає лише кінцевого слеша (/news → /news/), робимо
    постійну переадресацію. В іншому випадку — сторінка 404.
    """
    path = request.path_info
    if path.startswith("/api/"):  # для API відповідаємо JSON, а не HTML-сторінкою
        return JsonResponse({"detail": "Не знайдено."}, status=404)
    if not path.endswith("/"):
        try:
            match = resolve(path + "/")
        except Resolver404:
            match = None
        if match is not None and match.func is not unknown:
            return HttpResponsePermanentRedirect(request.path + "/")
    return not_found(request)


# ---------- Скарга на товар або послугу ----------
def complaint(request):
    errors = {}
    values = {
        "full_name": "",
        "email": "",
        "phone": "",
        "subject_type": "product",
        "subject": "",
        "description": "",
    }

    if request.method == "POST":
        for key in values:
            values[key] = request.POST.get(key, "").strip()

        if not values["full_name"]:
            errors["full_name"] = "Вкажіть ваше ім’я."
        if not values["email"] and not values["phone"]:
            errors["contact"] = "Вкажіть email або номер телефону."
        if values["subject_type"] not in ("product", "service"):
            errors["subject_type"] = "Оберіть товар або послугу."
        if not values["subject"]:
            errors["subject"] = "Вкажіть назву товару або послуги."
        if not values["description"]:
            errors["description"] = "Опишіть суть скарги."

        if not errors:
            return render(request, "complaint.html", {
                "submitted": True,
                "values": values,
            })

    return render(request, "complaint.html", {
        "errors": errors,
        "values": values,
    })

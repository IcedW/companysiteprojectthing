from django.http import HttpResponsePermanentRedirect
from django.shortcuts import render
from django.urls import Resolver404, resolve

from catalog.data import PRODUCTS
from news.data import NEWS

from .content import (ABOUT_PAGES, CONTACT_COUNTRIES, DEPARTMENTS, PEOPLE, STATS)


def home(request):
    return render(request, "home.html",
                  {"stats": STATS, "products": PRODUCTS[:6], "latest_news": NEWS[:3]})


# ---------- Керівництво ----------
def management(request):
    return render(request, "management.html", {"people": PEOPLE})


def person(request, slug):
    """/management/kovalenko ..."""
    found = next((p for p in PEOPLE if p["slug"] == slug), None)
    if found is None:
        return management(request)
    others = [p for p in PEOPLE if p["slug"] != slug]
    return render(request, "person.html", {"person": found, "others": others})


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
    if not path.endswith("/"):
        try:
            match = resolve(path + "/")
        except Resolver404:
            match = None
        if match is not None and match.func is not unknown:
            return HttpResponsePermanentRedirect(request.path + "/")
    return not_found(request)

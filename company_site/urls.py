from django.urls import include, path, re_path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # Окремі застосунки проєкту (кожен має власні urls.py)
    path("catalog/", include("catalog.urls")),
    path("news/", include("news.urls")),
    path("panel/", include("panel.urls")),  # кастомна панель керування
    path("accounts/", include("accounts.urls")),  # реєстрація, вхід, вихід
    path("api/v1/", include("api.urls")),  # REST API (Django REST Framework)

    # Керівництво: /management/, підрозділ /management/kovalenko, решта → розділ
    path("management/", views.management, name="management"),
    re_path(r"^management/(?P<slug>[-\w]+)/?$", views.person, name="person"),
    re_path(r"^management/.+$", views.management),

    # Про компанію: /about/history, /about/mission, /about/values
    path("about/", views.about, name="about"),
    re_path(r"^about/(?P<slug>[-\w]+)/?$", views.about_page, name="about-page"),
    re_path(r"^about/.+$", views.about),

    # Контакти: /contacts/france, /contacts/ukraine, /contacts/austria
    path("contacts/", views.contacts, name="contacts"),
    path("complaint/", views.complaint, name="complaint"),
    re_path(r"^contacts/(?P<country>[-\w]+)/?$", views.contacts_country, name="contacts-country"),
    re_path(r"^contacts/.+$", views.contacts),

    # Старий варіант адреси: /contact/... → /contacts/... (переадресація 301)
    re_path(r"^contact/(?P<rest>.*)$", RedirectView.as_view(url="/contacts/%(rest)s", permanent=True)),

    # Усе інше — неіснуючий розділ: 404 (або переадресація, якщо бракує слеша)
    re_path(r"^.*$", views.unknown),
]

handler404 = "company_site.views.not_found"

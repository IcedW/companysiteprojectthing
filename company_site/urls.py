from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("news/", views.news, name="news"),
    path("management/", views.management, name="management"),
    path("about/", views.about, name="about"),
    path("contacts/", views.contacts, name="contacts"),
    path("contact/", views.contacts, name="contact-alt"),

    # catch-all для кожного розділу — завжди ПІСЛЯ точних адрес.
    # <path:extra> ловить будь-який залишок, включно зі слешами,
    # тому /news/2026 і /news/a/b/c/ працюють однаково.
    path("news/<path:extra>", views.news, name="news-catchall"),
    path("management/<path:extra>", views.management, name="mgmt-catchall"),
    path("about/<path:extra>", views.about, name="about-catchall"),
    path("contacts/<path:extra>", views.contacts, name="contacts-catchall"),
    path("contact/<path:extra>", views.contacts, name="contact-alt-catchall"),
]

handler404 = "company_site.views.not_found"

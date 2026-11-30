"""Дані, доступні в кожному шаблоні: меню та активний розділ."""

NAV = [
    {"key": "home", "url": "home", "label": "Головна"},
    {"key": "catalog", "url": "catalog:index", "label": "Каталог"},
    {"key": "news", "url": "news:index", "label": "Новини"},
    {"key": "management", "url": "management", "label": "Керівництво"},
    {"key": "about", "url": "about", "label": "Про компанію"},
    {"key": "contacts", "url": "contacts", "label": "Контакти"},
    {"key": "complaint", "url": "complaint", "label": "Скарга"},
]
SEGMENTS = {item["url"].split(":")[0]: item["key"] for item in NAV if item["key"] != "home"}


# Дані компанії доступні в усіх шаблонах (шапка, підвал, смуга допомоги)
COMPANY = {
    "name": "Contoso Ltd.",
    "tagline": "програмне забезпечення для логістики та торгівлі.",
    "founded": 2009,
    "email": "info@contoso.example",
    "phone": "+38 044 123 45 67",
    "phone_href": "+380441234567",
    "cities": ["Київ", "Одеса", "Париж", "Відень"],
    "hours": {"days": "Пн – Пт", "time": "09:00 – 18:00"},
}
LABELS = {item["key"]: item["label"] for item in NAV}


def site(request):
    first = request.path_info.strip("/").split("/")[0]
    section = "home" if first == "" else SEGMENTS.get(first)
    return {"nav": NAV, "section": section, "section_label": LABELS.get(section, ""), "company": COMPANY}

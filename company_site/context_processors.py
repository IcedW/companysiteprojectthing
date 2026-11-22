"""Дані, доступні в кожному шаблоні: меню та активний розділ."""

NAV = [
    {"key": "home", "url": "home", "label": "Головна"},
    {"key": "catalog", "url": "catalog:index", "label": "Каталог"},
    {"key": "news", "url": "news:index", "label": "Новини"},
    {"key": "management", "url": "management", "label": "Керівництво"},
    {"key": "about", "url": "about", "label": "Про компанію"},
    {"key": "contacts", "url": "contacts", "label": "Контакти"},
]
SEGMENTS = {item["url"].split(":")[0]: item["key"] for item in NAV if item["key"] != "home"}


def site(request):
    first = request.path_info.strip("/").split("/")[0]
    section = "home" if first == "" else SEGMENTS.get(first)
    return {"nav": NAV, "section": section}

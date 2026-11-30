"""Кастомні фільтри шаблонів Contoso: {% load site_filters %}"""
from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()

NBSP = "\u00a0"


@register.filter
def money(value, currency="грн"):
    """58999 → «58 999,00 грн» (нерозривні пробіли, кома як роздільник копійок).

    Використання: {{ product.final_price|money }}  або  {{ x|money:"USD" }}
    """
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return value  # не число — повертаємо як є
    whole, _, cents = f"{amount:.2f}".partition(".")
    sign = "−" if whole.startswith("-") else ""
    digits = whole.lstrip("-")
    groups = []
    while digits:
        groups.insert(0, digits[-3:])
        digits = digits[:-3]
    return f"{sign}{NBSP.join(groups)},{cents}{NBSP}{currency}"


@register.filter
def plural_uk(number, forms):
    """Відмінювання за числом: 1 товар, 2 товари, 5 товарів.

    Використання: {{ n|plural_uk:"товар,товари,товарів" }}
    """
    one, few, many = [f.strip() for f in forms.split(",")]
    try:
        n = abs(int(number))
    except (TypeError, ValueError):
        return many
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many

import random
from datetime import datetime

from django.core.management.base import BaseCommand

from catalog import data as catalog_data
from catalog.models import Category, Product
from company_site.content import PEOPLE
from company_site.models import Employee
from news.data import NEWS
from news.models import NewsArticle

STEMS = {
    "gadgets": ["Смарт-годинник", "Планшет", "Навушники TWS", "Powerbank", "Фітнес-браслет", "Колонка"],
    "peripherals": ["Веб-камера", "Монітор", "Клавіатура", "Миша", "Мікрофон", "Док-станція"],
    "accessories": ["Чохол", "Кабель", "Зарядний пристрій", "Захисне скло", "Підставка", "Тримач"],
}
SERIES = ["Lite", "Pro", "Max", "Mini", "Plus", "Air"]
PRICE_RANGE = {"gadgets": (1200, 32000), "peripherals": (600, 15000), "accessories": (150, 2500)}


class Command(BaseCommand):
    help = ("Заповнює базу демонстраційними даними: категорії, товари, новини, співробітники. "
            "Додатково генерує товари, щоб перевірити пагінацію (за замовчуванням 112 товарів).")

    def add_arguments(self, parser):
        parser.add_argument("--products", type=int, default=112, help="скільки товарів має бути (типово 112); команда лише додає й оновлює, нічого не видаляє")

    def handle(self, *args, **options):
        total = max(options["products"], len(catalog_data.PRODUCTS))

        categories = {}
        for order, c in enumerate(catalog_data.CATEGORIES, start=1):
            categories[c.slug], _ = Category.objects.update_or_create(
                slug=c.slug, defaults={"name": c.name, "description": c.description, "sort_order": order})

        for p in catalog_data.PRODUCTS:  # товари з поточного сайту
            Product.objects.update_or_create(slug=p.slug, defaults={
                "category": categories[p.category], "name": p.name, "price": p.price, "discount": p.discount})

        rng = random.Random(42)  # детерміновано: однакові дані при кожному запуску
        slugs = list(categories)
        for i in range(1, total - len(catalog_data.PRODUCTS) + 1):
            slug = slugs[i % len(slugs)]
            low, high = PRICE_RANGE[slug]
            Product.objects.update_or_create(slug=f"demo-{i:03d}", defaults={
                "category": categories[slug],
                "name": f"{rng.choice(STEMS[slug])} {rng.choice(SERIES)} {i}",
                "price": round(rng.uniform(low, high), -1) or low,
                "discount": rng.choice([0, 0, 0, 5, 10, 15, 20]),
            })

        for index, n in enumerate(NEWS):
            NewsArticle.objects.update_or_create(title=n["title"], defaults={
                "category": n["category"], "text": n["text"], "is_featured": index < 3,
                "published_at": datetime.strptime(n["date"], "%d.%m.%Y").date()})

        for person in PEOPLE:
            Employee.objects.update_or_create(slug=person.slug, defaults={
                "full_name": person.name, "position": person.role, "hired_year": person.since,
                "bio": "\n\n".join(person.bio)})

        self.stdout.write(self.style.SUCCESS(
            f"Готово: категорій — {Category.objects.count()}, товарів — {Product.objects.count()}, "
            f"новин — {NewsArticle.objects.count()}, співробітників — {Employee.objects.count()}."))

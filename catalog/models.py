from decimal import ROUND_HALF_UP, Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from . import data as static_content


class Category(models.Model):
    """Категорія товарів: Гаджети, Периферія, Аксесуари."""

    name = models.CharField("Назва", max_length=80)
    slug = models.SlugField("Адреса (slug)", unique=True)
    description = models.TextField("Опис", blank=True)
    sort_order = models.PositiveSmallIntegerField("Порядок у меню", default=0)

    class Meta:
        verbose_name = "категорія"
        verbose_name_plural = "категорії"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """Товар каталогу. Належить одній категорії."""

    category = models.ForeignKey(
        Category, verbose_name="Категорія", on_delete=models.PROTECT, related_name="products"
    )
    name = models.CharField("Назва", max_length=120)
    slug = models.SlugField("Адреса (slug)", unique=True)
    price = models.DecimalField(
        "Ціна, грн", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    discount = models.PositiveSmallIntegerField(
        "Знижка, %", default=0, validators=[MaxValueValidator(100)]
    )

    class Meta:
        verbose_name = "товар"
        verbose_name_plural = "товари"
        ordering = ["category", "name"]

    def __str__(self):
        return self.name

    @property
    def final_price(self):
        """Ціна з урахуванням знижки."""
        value = self.price * (100 - self.discount) / Decimal(100)
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # ---- властивості для шаблонів (не змінюють схему бази даних) ----
    PREMIUM_FROM = 5000
    PLACEHOLDER_IMAGE = "catalog/img/placeholder.svg"

    @property
    def category_name(self):
        return self.category.name

    @property
    def is_premium(self):
        return self.price > self.PREMIUM_FROM

    @property
    def saving(self):
        """Скільки гривень економить знижка."""
        return self.price - self.final_price

    @property
    def _static(self):
        return static_content.BY_SLUG.get(self.slug)

    @property
    def image(self):
        return self._static.image if self._static else self.PLACEHOLDER_IMAGE

    @property
    def description(self):
        if self._static:
            return self._static.description
        return f"{self.name} — товар категорії «{self.category.name}». Докладний опис буде додано пізніше."

    @property
    def specs(self):
        if self._static:
            return self._static.specs
        return [("Категорія", self.category.name), ("Артикул", self.slug)]

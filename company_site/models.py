from datetime import date

from django.core.validators import MinValueValidator
from django.db import models


class Employee(models.Model):
    """Керівник / співробітник, який відображається в розділі «Керівництво»."""

    full_name = models.CharField("Ім’я та прізвище", max_length=100)
    slug = models.SlugField("Адреса профілю (slug)", unique=True)
    position = models.CharField("Посада", max_length=100)
    hired_year = models.PositiveSmallIntegerField("Рік початку роботи", validators=[MinValueValidator(1990)])
    bio = models.TextField("Біографія", blank=True)

    class Meta:
        verbose_name = "співробітник"
        verbose_name_plural = "співробітники"
        ordering = ["hired_year", "full_name"]

    def __str__(self):
        return f"{self.full_name} — {self.position}"

    @property
    def tenure(self):
        """Стаж у компанії, повних років."""
        return date.today().year - self.hired_year


class Complaint(models.Model):
    """Скарга на товар або послугу. Якщо товар не вказано — скарга на послугу."""

    product = models.ForeignKey(
        "catalog.Product", verbose_name="Товар", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="complaints",
    )
    full_name = models.CharField("Ім’я та прізвище", max_length=100)
    email = models.EmailField("Email")
    description = models.TextField("Опис скарги")
    created_at = models.DateTimeField("Створено", auto_now_add=True)

    class Meta:
        verbose_name = "скарга"
        verbose_name_plural = "скарги"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Скарга від {self.full_name} ({self.created_at:%d.%m.%Y})"

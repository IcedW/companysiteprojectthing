from django.db import models
from django.utils import timezone


class NewsArticle(models.Model):
    """Новина компанії."""

    CATEGORY_CHOICES = [
        ("releases", "Релізи"),
        ("events", "Події"),
        ("company", "Компанія"),
    ]

    title = models.CharField("Заголовок", max_length=150)
    category = models.CharField("Категорія", max_length=20, choices=CATEGORY_CHOICES, default="company")
    text = models.TextField("Текст")
    published_at = models.DateField("Дата публікації", default=timezone.localdate)
    is_featured = models.BooleanField("Показувати на головній", default=False)

    class Meta:
        verbose_name = "новина"
        verbose_name_plural = "новини"
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

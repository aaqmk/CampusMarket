from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from catalog.models import Category

class Listing(models.Model):
    class DealType(models.TextChoices):
        SALE = "sale", "Продажа"
        EXCHANGE = "exchange", "Обмен"
        BOTH = "both", "Продажа или обмен"

    class Condition(models.TextChoices):
        NEW = "new", "Новое"
        LIKE_NEW = "like_new", "Как новое"
        GOOD = "good", "Хорошее"
        USED = "used", "Есть следы использования"

    class Status(models.TextChoices):
        ACTIVE = "active", "Активно"
        SOLD = "sold", "Продано"
        HIDDEN = "hidden", "Скрыто"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="listings", verbose_name="Автор")
    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 related_name="listings", verbose_name="Категория")
    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание")
    price = models.DecimalField("Цена, ₽", max_digits=12, decimal_places=2,
                                validators=[MinValueValidator(0)])
    condition = models.CharField("Состояние", max_length=20, choices=Condition.choices)
    deal_type = models.CharField("Тип сделки", max_length=20, choices=DealType.choices, default=DealType.SALE)
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "объявление"
        verbose_name_plural = "Объявления"

    def __str__(self):
        return self.title

class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE,
                                related_name="images", verbose_name="Объявление")
    image = models.ImageField("Фотография", upload_to="listings/%Y/%m/")
    uploaded_at = models.DateTimeField("Загружено", auto_now_add=True)

    class Meta:
        verbose_name = "фотография объявления"
        verbose_name_plural = "Фотографии объявлений"

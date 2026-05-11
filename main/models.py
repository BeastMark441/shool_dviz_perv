from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models


class SiteSettings(models.Model):
    key = models.SlugField(unique=True, default="default", editable=False)
    title = models.CharField(max_length=200, default="Движение Первых")
    subtitle = models.CharField(
        max_length=255,
        blank=True,
        default="Школьное отделение МАОУ СОШ №1 — новости, проекты и инициативы",
    )
    content = models.TextField(
        default=(
            "Добро пожаловать на страницу школьного отделения «Движение Первых».\n\n"
            "Это движение, которое создаётся вместе с детьми и для детей, даёт новые возможности "
            "и помогает каждому школьнику внести вклад в развитие страны.\n\n"
            "Клуб «Вжухман» создан в сентябре 2021 года. Мы объединяем тех, кто не боится "
            "выходить за рамки обыденности, придумывать необычные идеи и запускать смелые проекты."
        )
    )
    hero_image = models.ImageField(upload_to="hero/", blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Настройки сайта / О нас"
        verbose_name_plural = "Настройки сайта / О нас"

    def clean(self) -> None:
        if self.key != "default":
            raise ValidationError({"key": "Разрешена только запись с key='default'."})

    def save(self, *args, **kwargs) -> None:
        self.key = "default"
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return "О нас"


class VKNewsPost(models.Model):
    ATTACHMENT_NONE = "none"
    ATTACHMENT_PHOTO = "photo"
    ATTACHMENT_VIDEO = "video"
    ATTACHMENT_CHOICES = [
        (ATTACHMENT_NONE, "Нет"),
        (ATTACHMENT_PHOTO, "Фото"),
        (ATTACHMENT_VIDEO, "Видео"),
    ]

    vk_post_id = models.BigIntegerField(unique=True)
    post_date = models.DateTimeField(db_index=True)
    text = models.TextField(blank=True, default="")
    short_text = models.CharField(max_length=280, blank=True, default="")
    post_url = models.URLField(max_length=500)
    image_url = models.URLField(max_length=800, blank=True, default="")
    video_url = models.URLField(max_length=800, blank=True, default="")
    attachment_type = models.CharField(
        max_length=10, choices=ATTACHMENT_CHOICES, default=ATTACHMENT_NONE
    )
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Новость VK"
        verbose_name_plural = "Новости VK"
        ordering = ["-post_date"]
        indexes = [
            models.Index(fields=["-post_date"]),
        ]

    def __str__(self) -> str:
        return f"VK #{self.vk_post_id}"


class FeatureCard(models.Model):
    ICON_COMMUNITY = "community"
    ICON_PROJECTS = "projects"
    ICON_GROWTH = "growth"
    ICON_PRACTICES = "practices"
    ICON_SUPPORT = "support"
    ICON_CHOICES = [
        (ICON_COMMUNITY, "Сообщества"),
        (ICON_PROJECTS, "Проекты"),
        (ICON_GROWTH, "Развитие"),
        (ICON_PRACTICES, "Практики"),
        (ICON_SUPPORT, "Поддержка"),
    ]

    title = models.CharField(max_length=140)
    description = models.CharField(max_length=240)
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default=ICON_COMMUNITY)
    order = models.PositiveSmallIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Карточка (блоки информации)"
        verbose_name_plural = "Карточки (блоки информации)"
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return self.title


class StatMetric(models.Model):
    value = models.CharField(max_length=40)
    label = models.CharField(max_length=160)
    order = models.PositiveSmallIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Метрика"
        verbose_name_plural = "Метрики"
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return f"{self.value} — {self.label}"

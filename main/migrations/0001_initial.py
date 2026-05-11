from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="SiteSettings",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.SlugField(default="default", editable=False, unique=True)),
                ("title", models.CharField(default="Движение Первых", max_length=200)),
                (
                    "subtitle",
                    models.CharField(
                        blank=True,
                        default="Школьное отделение МАОУ СОШ №1 — новости, проекты и инициативы",
                        max_length=255,
                    ),
                ),
                (
                    "content",
                    models.TextField(
                        default=(
                            "Добро пожаловать на страницу школьного отделения «Движение Первых».\n\n"
                            "Это движение, которое создаётся вместе с детьми и для детей, даёт новые возможности "
                            "и помогает каждому школьнику внести вклад в развитие страны.\n\n"
                            "Клуб «Вжухман» создан в сентябре 2021 года. Мы объединяем тех, кто не боится "
                            "выходить за рамки обыденности, придумывать необычные идеи и запускать смелые проекты."
                        )
                    ),
                ),
                ("hero_image", models.ImageField(blank=True, null=True, upload_to="hero/")),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Настройки сайта / О нас",
                "verbose_name_plural": "Настройки сайта / О нас",
            },
        ),
        migrations.CreateModel(
            name="VKNewsPost",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("vk_post_id", models.BigIntegerField(unique=True)),
                ("post_date", models.DateTimeField(db_index=True)),
                ("text", models.TextField(blank=True, default="")),
                ("short_text", models.CharField(blank=True, default="", max_length=280)),
                ("post_url", models.URLField(max_length=500)),
                ("image_url", models.URLField(blank=True, default="", max_length=800)),
                ("video_url", models.URLField(blank=True, default="", max_length=800)),
                (
                    "attachment_type",
                    models.CharField(
                        choices=[("none", "Нет"), ("photo", "Фото"), ("video", "Видео")],
                        default="none",
                        max_length=10,
                    ),
                ),
                ("is_published", models.BooleanField(db_index=True, default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Новость VK",
                "verbose_name_plural": "Новости VK",
                "ordering": ["-post_date"],
            },
        ),
        migrations.AddIndex(
            model_name="vknewspost",
            index=models.Index(fields=["-post_date"], name="main_vknews_post_date_idx"),
        ),
    ]


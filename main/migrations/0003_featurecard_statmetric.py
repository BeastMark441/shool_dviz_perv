from django.db import migrations, models


def seed_blocks(apps, schema_editor):
    FeatureCard = apps.get_model("main", "FeatureCard")
    StatMetric = apps.get_model("main", "StatMetric")

    if not FeatureCard.objects.exists():
        FeatureCard.objects.bulk_create(
            [
                FeatureCard(
                    title="Платформа для молодёжных сообществ",
                    description="Создавайте школьные команды, клубы и инициативные группы, объединяйте единомышленников.",
                    icon="community",
                    order=10,
                ),
                FeatureCard(
                    title="Доступ к сильным проектам",
                    description="Подключайтесь к федеральным и региональным программам и находите новые возможности.",
                    icon="projects",
                    order=20,
                ),
                FeatureCard(
                    title="Среда для развития и самореализации",
                    description="Участвуйте в мероприятиях, прокачивайте навыки и пробуйте роли в команде.",
                    icon="growth",
                    order=30,
                ),
                FeatureCard(
                    title="База практик и сценариев",
                    description="Берите готовые форматы и идеи для событий, уроков и классных часов.",
                    icon="practices",
                    order=40,
                ),
                FeatureCard(
                    title="Поддержка для ваших идей",
                    description="Становитесь автором проекта и получайте помощь в организации и продвижении.",
                    icon="support",
                    order=50,
                ),
            ]
        )

    if not StatMetric.objects.exists():
        StatMetric.objects.bulk_create(
            [
                StatMetric(value="15+ млн", label="участников на платформе", order=10),
                StatMetric(value="25", label="флагманских направлений и проектов", order=20),
                StatMetric(value="1100+", label="региональных инициатив", order=30),
            ]
        )


class Migration(migrations.Migration):
    dependencies = [("main", "0002_seed_sitesettings")]

    operations = [
        migrations.CreateModel(
            name="FeatureCard",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=140)),
                ("description", models.CharField(max_length=240)),
                (
                    "icon",
                    models.CharField(
                        choices=[
                            ("community", "Сообщества"),
                            ("projects", "Проекты"),
                            ("growth", "Развитие"),
                            ("practices", "Практики"),
                            ("support", "Поддержка"),
                        ],
                        default="community",
                        max_length=20,
                    ),
                ),
                ("order", models.PositiveSmallIntegerField(db_index=True, default=0)),
                ("is_active", models.BooleanField(db_index=True, default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Карточка (блоки информации)",
                "verbose_name_plural": "Карточки (блоки информации)",
                "ordering": ["order", "id"],
            },
        ),
        migrations.CreateModel(
            name="StatMetric",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("value", models.CharField(max_length=40)),
                ("label", models.CharField(max_length=160)),
                ("order", models.PositiveSmallIntegerField(db_index=True, default=0)),
                ("is_active", models.BooleanField(db_index=True, default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Метрика",
                "verbose_name_plural": "Метрики",
                "ordering": ["order", "id"],
            },
        ),
        migrations.RunPython(seed_blocks, migrations.RunPython.noop),
    ]


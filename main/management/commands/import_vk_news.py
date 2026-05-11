from __future__ import annotations

import datetime as dt

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from main.models import VKNewsPost
from main.services.vk import VKServiceError, iter_posts_since
from main.utils import clean_vk_text, smart_excerpt


class Command(BaseCommand):
    help = "Импортирует новости из VK (wall.get) и сохраняет их в базе без дубликатов."

    def add_arguments(self, parser):
        parser.add_argument("--domain", default=settings.VK_GROUP_DOMAIN)
        parser.add_argument("--start-date", default=settings.VK_IMPORT_START_DATE)
        parser.add_argument("--max-posts", type=int, default=0)

    def handle(self, *args, **options):
        domain: str = options["domain"]
        start_raw: str = options["start_date"]
        max_posts: int = int(options["max_posts"] or 0)

        try:
            start_date = dt.date.fromisoformat(start_raw)
        except ValueError as exc:
            raise CommandError(f"Invalid --start-date: {start_raw}. Expected YYYY-MM-DD.") from exc

        try:
            posts = iter_posts_since(domain=domain, start_date=start_date)
        except VKServiceError as exc:
            raise CommandError(str(exc)) from exc

        if max_posts > 0:
            posts = posts[:max_posts]

        created = 0
        updated = 0

        with transaction.atomic():
            for p in posts:
                text = clean_vk_text(p.text)
                short_text = smart_excerpt(text)
                obj, was_created = VKNewsPost.objects.update_or_create(
                    vk_post_id=p.vk_post_id,
                    defaults={
                        "post_date": p.post_date,
                        "text": text,
                        "short_text": short_text,
                        "post_url": p.post_url,
                        "image_url": p.image_url,
                        "video_url": p.video_url,
                        "attachment_type": p.attachment_type,
                    },
                )
                if was_created:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"VK import done. domain={domain} start_date={start_date} created={created} updated={updated}"
            )
        )

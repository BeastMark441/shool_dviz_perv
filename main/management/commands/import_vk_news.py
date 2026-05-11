from __future__ import annotations

import datetime as dt

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from main.models import VKNewsPost
from main.services.vk import VKPublicScrapeError, VKServiceError, fetch_public_post, iter_posts_since, scrape_latest_post_urls
from main.utils import clean_vk_text, smart_excerpt


class Command(BaseCommand):
    help = "Импортирует новости из VK и сохраняет их в базе без дубликатов (API wall.get или public-scrape)."

    def add_arguments(self, parser):
        parser.add_argument("--domain", default=settings.VK_GROUP_DOMAIN)
        parser.add_argument("--start-date", default=settings.VK_IMPORT_START_DATE)
        parser.add_argument("--max-posts", type=int, default=0)
        parser.add_argument(
            "--mode",
            choices=["auto", "api", "scrape"],
            default="auto",
            help="auto: API if VK_ACCESS_TOKEN set else scrape; api: use wall.get; scrape: parse public vk.com HTML",
        )

    def handle(self, *args, **options):
        domain: str = options["domain"]
        start_raw: str = options["start_date"]
        max_posts: int = int(options["max_posts"] or 0)
        mode: str = options["mode"]

        try:
            start_date = dt.date.fromisoformat(start_raw)
        except ValueError as exc:
            raise CommandError(f"Invalid --start-date: {start_raw}. Expected YYYY-MM-DD.") from exc

        if mode == "auto":
            mode = "api" if settings.VK_ACCESS_TOKEN else "scrape"

        if mode == "api":
            try:
                posts = iter_posts_since(domain=domain, start_date=start_date)
            except VKServiceError as exc:
                raise CommandError(str(exc)) from exc
        else:
            try:
                urls = scrape_latest_post_urls(domain=domain, limit=max_posts or 30)
                posts = [fetch_public_post(u) for u in urls]
            except VKPublicScrapeError as exc:
                raise CommandError(str(exc)) from exc

        if max_posts > 0:
            posts = posts[:max_posts]
        posts = [p for p in posts if p.post_date.date() >= start_date]

        created = 0
        updated = 0

        with transaction.atomic():
            for p in posts:
                text = clean_vk_text(p.text)
                short_text = smart_excerpt(text)
                _, was_created = VKNewsPost.objects.update_or_create(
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
                f"VK import done. mode={mode} domain={domain} start_date={start_date} created={created} updated={updated}"
            )
        )

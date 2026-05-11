import json

from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import TemplateView

from .models import SiteSettings, VKNewsPost
from .models import FeatureCard, StatMetric
from .services.vk import parse_wall_item
from .utils import clean_vk_text, smart_excerpt


class HomeView(TemplateView):
    template_name = "main/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        about, _ = SiteSettings.objects.get_or_create(key="default")
        news = (
            VKNewsPost.objects.filter(is_published=True)
            .only("post_date", "short_text", "post_url", "image_url", "video_url", "attachment_type")
            .order_by("-post_date")[: settings.HOME_NEWS_LIMIT]
        )
        features = FeatureCard.objects.filter(is_active=True).order_by("order", "id")
        stats = StatMetric.objects.filter(is_active=True).order_by("order", "id")
        context.update(
            {
                "about": about,
                "news": news,
                "features": features,
                "stats": stats,
                "external_wzmn_url": settings.EXTERNAL_WZMN_URL,
                "now": timezone.now(),
            }
        )
        return context


@csrf_exempt
def vk_callback(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except ValueError:
        return HttpResponseBadRequest("invalid json")

    if settings.VK_CALLBACK_SECRET:
        if payload.get("secret") != settings.VK_CALLBACK_SECRET:
            return HttpResponseForbidden("forbidden")

    if settings.VK_CALLBACK_GROUP_ID:
        try:
            if int(payload.get("group_id") or 0) != int(settings.VK_CALLBACK_GROUP_ID):
                return HttpResponseForbidden("forbidden")
        except ValueError:
            return HttpResponseForbidden("forbidden")

    event_type = payload.get("type")
    if event_type == "confirmation":
        if not settings.VK_CALLBACK_CONFIRMATION:
            return HttpResponseBadRequest("missing confirmation")
        return HttpResponse(settings.VK_CALLBACK_CONFIRMATION)

    if event_type == "wall_post_new":
        item = payload.get("object") or {}
        parsed = parse_wall_item(item)
        if parsed:
            text = clean_vk_text(parsed.text)
            VKNewsPost.objects.update_or_create(
                vk_post_id=parsed.vk_post_id,
                defaults={
                    "post_date": parsed.post_date,
                    "text": text,
                    "short_text": smart_excerpt(text),
                    "post_url": parsed.post_url,
                    "image_url": parsed.image_url,
                    "video_url": parsed.video_url,
                    "attachment_type": parsed.attachment_type,
                },
            )
        return HttpResponse("ok")

    return HttpResponse("ok")

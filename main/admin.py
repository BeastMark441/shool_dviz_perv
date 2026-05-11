from django.contrib import admin

from .models import FeatureCard, SiteSettings, StatMetric, VKNewsPost


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fields = ("title", "subtitle", "content", "hero_image")

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.action(description="Опубликовать выбранные")
def publish_selected(modeladmin, request, queryset):
    queryset.update(is_published=True)


@admin.action(description="Скрыть выбранные")
def unpublish_selected(modeladmin, request, queryset):
    queryset.update(is_published=False)


@admin.register(VKNewsPost)
class VKNewsPostAdmin(admin.ModelAdmin):
    list_display = ("vk_post_id", "post_date", "attachment_type", "is_published")
    list_filter = ("is_published", "attachment_type", "post_date")
    search_fields = ("vk_post_id", "text", "short_text", "post_url")
    ordering = ("-post_date",)
    actions = (publish_selected, unpublish_selected)


@admin.register(FeatureCard)
class FeatureCardAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order", "is_active")
    list_filter = ("is_active", "icon")
    search_fields = ("title", "description")
    ordering = ("order", "id")


@admin.register(StatMetric)
class StatMetricAdmin(admin.ModelAdmin):
    list_display = ("value", "label", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("value", "label")
    ordering = ("order", "id")

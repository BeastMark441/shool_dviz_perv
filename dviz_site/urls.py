from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from main.views import HomeView, NewsListView, vk_callback, vk_media_proxy

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("news/", NewsListView.as_view(), name="news_list"),
    path("vk/callback/", vk_callback, name="vk_callback"),
    path("vk/media/", vk_media_proxy, name="vk_media_proxy"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

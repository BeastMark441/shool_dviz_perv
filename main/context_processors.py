from django.conf import settings


def site_meta(request):
    return {
        "site_name": settings.SITE_NAME,
        "site_description": settings.SITE_DESCRIPTION,
        "external_wzmn_url": settings.EXTERNAL_WZMN_URL,
        "external_vk_url": settings.EXTERNAL_VK_URL,
    }

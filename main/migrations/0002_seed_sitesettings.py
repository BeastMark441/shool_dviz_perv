from django.db import migrations


def seed_sitesettings(apps, schema_editor):
    SiteSettings = apps.get_model("main", "SiteSettings")
    SiteSettings.objects.get_or_create(key="default")


class Migration(migrations.Migration):
    dependencies = [("main", "0001_initial")]

    operations = [migrations.RunPython(seed_sitesettings, migrations.RunPython.noop)]


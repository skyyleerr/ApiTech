from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("apiario", "0003_produccionmiel_referencia_importacion")]
    operations = [migrations.AddField(model_name="sensor", name="archivado", field=models.BooleanField(default=False, db_index=True))]

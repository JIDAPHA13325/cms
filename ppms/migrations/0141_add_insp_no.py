# filepath: d:\DJ\cmsgcme260525\ppms\migrations\0141_add_insp_no.py
from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('ppms', '0140_inspdoc'),
    ]

    operations = [
        migrations.AddField(
            model_name='inspdoc',
            name='insp_no',
            field=models.CharField(max_length=50, unique=True, default='TEMP'),
            preserve_default=False,
        ),
    ]
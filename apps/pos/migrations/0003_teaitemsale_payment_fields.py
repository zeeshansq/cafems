# Generated manually for structured POS payment fields.
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("pos", "0002_teaitemsale_order_reference"),
    ]

    operations = [
        migrations.AddField(
            model_name="teaitemsale",
            name="amount_tendered",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=10,
                null=True,
                verbose_name="amount tendered",
            ),
        ),
        migrations.AddField(
            model_name="teaitemsale",
            name="change_returned",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=10,
                null=True,
                verbose_name="change returned",
            ),
        ),
    ]

from django.db import migrations, models
import marketplace.models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0004_auction_bid'),
    ]

    operations = [
        migrations.AddField(
            model_name='auction',
            name='image2',
            field=models.ImageField(blank=True, null=True, upload_to='auctions/', validators=[marketplace.models.validate_image_size]),
        ),
        migrations.AddField(
            model_name='auction',
            name='image3',
            field=models.ImageField(blank=True, null=True, upload_to='auctions/', validators=[marketplace.models.validate_image_size]),
        ),
    ]

from django.db import migrations, models
import fernet_fields.fields


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=97)),
                ('last_login', models.DateTimeField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('username', models.CharField(max_length=30, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Product',
            fields=[
                ('product_id', models.AutoField(primary_key=True, serialize=False)),
                ('product_name', models.CharField(max_length=50, unique=True)),
                ('product_image_path', models.CharField(max_length=100, unique=True)),
                ('recommended_price', models.IntegerField()),
                ('description', models.CharField(max_length=250)),
            ],
        ),
        migrations.CreateModel(
            name='Card',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('data', models.BinaryField()),
                ('amount', models.IntegerField()),
                ('fp', models.CharField(max_length=100, unique=True)),
                ('used', models.BooleanField(default=False)),
                ('product', models.ForeignKey(default=None, on_delete=models.CASCADE, to='LegacySite.Product')),
                ('user', models.ForeignKey(on_delete=models.CASCADE, to='LegacySite.User')),
            ],
        ),
    ]

from django.db import models
from django.contrib.auth.models import AbstractBaseUser
from django.contrib.auth.backends import BaseBackend
from . import extras
try:
    from fernet_fields.fields import EncryptedField
except Exception:
    EncryptedField = None
    raise ImportError("django-fernet-fields is required for encrypted card storage.")


class EncryptedBinaryField(models.BinaryField):
    """Encrypt/decrypt binary payloads using the fernet_fields.EncryptedField machinery."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if EncryptedField is None:
            raise ImportError("fernet_fields.EncryptedField is required for EncryptedBinaryField")
        self._ef = EncryptedField()

    @property
    def fernet(self):
        return self._ef.fernet

    def get_db_prep_save(self, value, connection):
        if value is None:
            return None
        return EncryptedField.get_db_prep_save(self._ef, value, connection)

    def from_db_value(self, value, expression, connection, *args):
        if value is None:
            return value
        return self.fernet.decrypt(bytes(value))


# Create your models here.
class User(AbstractBaseUser):
    username = models.CharField(max_length=30, unique=True)
    password = models.CharField(max_length=97)
    is_active = models.BooleanField(default=True)
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['password']

class OurBackend(BaseBackend):
    def authenticate(self, request, username, password):
        assert(None not in [username, password])
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return None
        pwrd_valid = extras.check_password(user, password)
        if pwrd_valid:
            return user
        return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=50, unique=True)
    product_image_path = models.CharField(max_length=100, unique=True)
    recommended_price = models.IntegerField()
    description = models.CharField(max_length=250)

class Card(models.Model):
    id = models.AutoField(primary_key=True)
    # Encrypted at rest using fernet-backed BinaryField
    data = EncryptedBinaryField()
    product = models.ForeignKey('LegacySite.Product', on_delete=models.CASCADE, default=None)
    amount = models.IntegerField()
    fp = models.CharField(max_length=100, unique=True)
    user = models.ForeignKey('LegacySite.User', on_delete=models.CASCADE)
    used = models.BooleanField(default=False)

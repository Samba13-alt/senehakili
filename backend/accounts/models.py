from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError("Le numéro de téléphone est obligatoire.")
        phone_number = phone_number.strip()
        extra_fields.setdefault('username', phone_number)
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', User.Role.ADMIN)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone_number, password, **extra_fields)

class User(AbstractUser):
    class Role(models.TextChoices):
        FARMER = 'farmer', 'Agriculteur'
        TECHNICIAN = 'technician', 'Technicien Agricole'
        COOPERATIVE_ADMIN = 'cooperative_admin', 'Gestionnaire Coopérative'
        ADMIN = 'admin', 'Administrateur'

    class Language(models.TextChoices):
        FRENCH = 'fr', 'Français'
        BAMBARA = 'bm', 'Bambara'

    phone_number = models.CharField(max_length=20, unique=True, verbose_name="Numéro de téléphone")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.FARMER, verbose_name="Rôle")
    language = models.CharField(max_length=5, choices=Language.choices, default=Language.FRENCH, verbose_name="Langue préférée")
    region = models.CharField(max_length=100, blank=True, null=True, verbose_name="Région du Mali")
    circle = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cercle")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.get_full_name() or self.phone_number} ({self.get_role_display()})"

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email)
        user  = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    LEVEL_CHOICES = [
        ("beginner",     "Beginner (A1/A2)"),
        ("intermediate", "Intermediate (B1/B2)"),
        ("advanced",     "Advanced (C1/C2)"),
    ]

    email      = models.EmailField(unique=True)
    name       = models.CharField(max_length=150)
    level      = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="beginner")
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects  = UserManager()
    USERNAME_FIELD  = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        db_table = "accounts_user"

    def __str__(self):
        return f"{self.name} <{self.email}>"

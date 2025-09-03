from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model that uses email as the primary identifier instead of username.
    Extends Django's AbstractBaseUser and PermissionsMixin for authentication and authorization functionality.
    """
    
    # Required fields for user authentication
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    
    # Optional personal information fields
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    
    # Status fields for user account management
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # Timestamp fields for tracking user activity
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)

    # Custom manager for user creation
    objects = UserManager()

    # Field used as the unique identifier for authentication
    USERNAME_FIELD = "email"
    
    # Required fields when creating a user via createsuperuser command
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"

    # Many-to-Many relationship with Group model
    groups = models.ManyToManyField(
        "auth.Group",
        verbose_name="groups",
        blank=True,
        help_text="The groups this user belongs to.",
        related_name="accounts_user_set",
        related_query_name="accounts_user",
    )

    # Many-to-Many relationship with Permission model
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        verbose_name="user permissions",
        blank=True,
        help_text="Specific permissions for this user.",
        related_name="accounts_user_set",
        related_query_name="accounts_user",
    )

    def __str__(self):
        """
        String representation of the User model.
        Returns the email address as the identifier.
        """
        return self.email

    def get_full_name(self):
        """
        Return the full name of the user (first name + last name).
        Returns empty string if both names are empty.
        """
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        """
        Return the short name of the user (first name only).
        """
        return self.first_name
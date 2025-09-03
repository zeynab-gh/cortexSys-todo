from django.contrib.auth.models import BaseUserManager
from django.core.exceptions import ValidationError
from django.core.validators import validate_email


class UserManager(BaseUserManager):
    """
    Custom user manager for the User model.
    Provides methods for creating regular users and superusers.
    """
    
    def create_user(self, email, username, password=None, **extra_fields):
        """
        Create and save a regular user with the given email, username and password.
        
        Args:
            email (str): User's email address
            username (str): User's username
            password (str): User's password
            **extra_fields: Additional user fields
            
        Returns:
            User: The created user object
            
        Raises:
            ValueError: If email or username is not provided or email is invalid
        """
        if not email:
            raise ValueError("Users must have an email address")
        if not username:
            raise ValueError("Users must have a username")
        
        # Validate email format
        try:
            validate_email(email)
        except ValidationError:
            raise ValueError("Enter a valid email address")

        # Normalize email address (lowercase domain part)
        email = self.normalize_email(email)
        
        # Create user instance
        user = self.model(email=email, username=username, **extra_fields)
        
        # Set password (hashed)
        user.set_password(password)
        
        # Save user to database
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        """
        Create and save a superuser with the given email, username and password.
        
        Args:
            email (str): Superuser's email address
            username (str): Superuser's username
            password (str): Superuser's password
            **extra_fields: Additional user fields
            
        Returns:
            User: The created superuser object
            
        Raises:
            ValueError: If is_staff or is_superuser is not set to True
        """
        # Set default values for superuser
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        # Validate superuser permissions
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        # Create the superuser using the create_user method
        return self.create_user(email, username, password, **extra_fields)
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

from django.db import models

# Create your models here.
class StudentManager(BaseUserManager):

    def create_user(self, student_id, email, full_name, password=None, **extra_fields):
        if not student_id:
            raise ValueError("Student ID is required")
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(student_id=student_id, email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, student_id, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(student_id, email, full_name, password, **extra_fields)

class Student(AbstractBaseUser, PermissionsMixin):
    

    student_id      = models.CharField(max_length=50, unique=True)
    email           = models.EmailField(unique=True)
    full_name       = models.CharField(max_length=150)
    phone           = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to="profile_pics/", blank=True, null=True)
    bio             = models.TextField(blank=True)
    branch          = models.CharField(max_length=80, blank=True)
    current_year    = models.CharField(
        max_length=1,
        choices=[
            ('', 'Select current year'),
            ('1', '1st Year'),
            ('2', '2nd Year'),
            ('3', '3rd Year'),
            ('4', '4th Year'),
        ],
        blank=True,
    )
    is_active       = models.BooleanField(default=True)
    is_staff        = models.BooleanField(default=False)
    is_verified     = models.BooleanField(default=False)
    date_joined     = models.DateField(auto_now_add=True)
    
    objects = StudentManager()

    USERNAME_FIELD  = "student_id"
    REQUIRED_FIELDS = ["email", "full_name"]

    class Meta:
        verbose_name        = "Student"
        verbose_name_plural = "Students"

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"

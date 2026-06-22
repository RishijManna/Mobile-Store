from django.db import models
from django.contrib.auth.models import User


class Post(models.Model):

    CATEGORY_CHOICES = [
        ('phones', 'Phones'),
        ('headphones', 'Headphones'),
        ('earbuds', 'Earbuds'),
        ('chargers', 'Chargers'),
        ('phone_cover', 'Phone Cover'),
        ('power_banks', 'Power Banks'),
        ('fridge', 'Fridge'),
        ('washing_machine', 'Washing Machine'),
        ('tv', 'TV'),
        ('ac', 'AC'),
        ('laptop', 'Laptop'),  # ADDED Laptop category
        ('others', 'Others'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    cover_image = models.ImageField(upload_to='cover_images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# Site Banner Model for Festival/Event Images
class SiteBanner(models.Model):
    banner_image = models.ImageField(upload_to='banners/', help_text="Upload festival/event banner image")
    is_active = models.BooleanField(default=True, help_text="Show this banner on homepage")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Banner - {self.created_at.strftime('%Y-%m-%d')}"
    
    class Meta:
        ordering = ['-created_at']


# Favorite Model
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')  # Prevents duplicate favorites

    def __str__(self):
        return f"{self.user.username} - {self.post.title}"


# Product Variant Model
class ProductVariant(models.Model):

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='variants'
    )

    color = models.CharField(max_length=50)  # REQUIRED

    storage = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )  # OPTIONAL

    ram = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )  # OPTIONAL

    battery_capacity = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )  # OPTIONAL

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )  # REQUIRED

    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )  # REQUIRED

    final_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):

        discount_amount = (
            self.price * self.discount_percent
        ) / 100

        self.final_price = (
            self.price - discount_amount
        )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.post.title} - {self.color}"


# Product Image Model
class ProductImage(models.Model):

    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(
        upload_to='products/'
    )

    def __str__(self):
        return f"Image for {self.variant}"
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

class Category(models.Model):
    """Catégories de produits ou services."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    """Produits ou services offerts."""
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    image = models.ImageField(upload_to='products/')
    is_service = models.BooleanField(default=False) # True si c'est un service comme le forage

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    """Images supplémentaires pour un produit (galerie)."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ImageField(upload_to='products/gallery/')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Image de {self.product.name}"

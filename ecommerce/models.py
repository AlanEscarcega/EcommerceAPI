from django.db import models
from django.core.exceptions import ValidationError


class Customer(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    city = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()

    def clean(self):
        if self.stock < 0:
            raise ValidationError("Stock no puede ser negativo")

    def __str__(self):
        return self.name


class Order(models.Model):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="orders"
    )
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def update_total(self):
        self.total_amount = sum(item.subtotal for item in self.items.all())

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.update_total()
        super().save(update_fields=["total_amount"])

    def __str__(self):
        return f"Order {self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def clean(self):
        if self.quantity < 1:
            raise ValidationError("Cantidad mínima es 1")

        if self.product.stock < self.quantity:
            raise ValidationError("Stock insuficiente")

    def save(self, *args, **kwargs):
        self.subtotal = self.product.price * self.quantity

        # Reducir stock
        self.product.stock -= self.quantity
        self.product.save()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

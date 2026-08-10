from django.db import models
from django.db.models import Sum

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_qty = models.IntegerField(default=0)

    def __str__(self):
        return self.name

    @property
    def is_low_stock(self):
        return self.stock_qty <= 10

    @property
    def status(self):
        return "Low Stock" if self.stock_qty <= 10 else "In Stock"

class Buyer(models.Model):
    name = models.CharField(max_length=100)
    shop_name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.name} ({self.shop_name})"

    @property
    def total_sales(self):
        sales = self.sale_set.all()
        return sum(sale.total_amount for sale in sales)

    @property
    def total_deposit(self):
        result = self.sale_set.aggregate(total=Sum('paid'))
        return result['total'] or 0

    @property
    def remaining_due(self):
        return self.total_sales - self.total_deposit

class Sale(models.Model):
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE)
    paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Invoice #{self.id} - {self.buyer.name} - {self.date}"

    @property
    def total_amount(self):
        return sum(item.total_amount for item in self.items.all())

    @property
    def total_quantity(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def due_amount(self):
        return self.total_amount - self.paid

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} ({self.quantity})"

    @property
    def total_amount(self):
        return self.quantity * self.price

    def save(self, *args, **kwargs):
        if self.pk:
            old_item = SaleItem.objects.get(pk=self.pk)
            diff = self.quantity - old_item.quantity
            self.product.stock_qty -= diff
            self.product.save()
        else:
            self.product.stock_qty -= self.quantity
            self.product.save()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        self.product.stock_qty += self.quantity
        self.product.save()
        super().delete(*args, **kwargs)

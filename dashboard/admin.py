from django.contrib import admin
from .models import Category, Product, Buyer, Sale, SaleItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'purchase_price', 'sale_price', 'stock_qty', 'status')
    search_fields = ('name', 'category__name')
    list_filter = ('category',)

@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ('name', 'shop_name', 'address', 'phone_number')
    search_fields = ('name', 'shop_name', 'phone_number')

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'total_amount', 'paid', 'due_amount', 'date')
    search_fields = ('buyer__name',)
    list_filter = ('date',)
    inlines = [SaleItemInline]

from django import forms
from .models import Buyer, Product, Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name (e.g. Food, Beverages)'}),
        }

class BuyerForm(forms.ModelForm):
    class Meta:
        model = Buyer
        fields = ['name', 'shop_name', 'address', 'phone_number']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Enter Buyer Name'}),
            'shop_name': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Enter Shop Name'}),
            'address': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Enter Address'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': '01XXXXXXXXX'}),
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'purchase_price', 'sale_price', 'stock_qty']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter product name'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'stock_qty': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
        }

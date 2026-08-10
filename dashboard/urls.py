from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_index, name='dashboard_index'),
    
    # Buyers
    path('buyers/', views.buyers_list, name='buyers_list'),
    path('buyers/edit/<int:pk>/', views.buyer_edit, name='buyer_edit'),
    path('buyers/delete/<int:pk>/', views.buyer_delete, name='buyer_delete'),
    
    # Sales
    path('sales/', views.sales_list, name='sales_list'),
    path('sales/edit/<int:pk>/', views.sale_edit, name='sale_edit'),
    path('sales/delete/<int:pk>/', views.sale_delete, name='sale_delete'),
    
    # Stock / Products / Categories
    path('stock/', views.stock_report, name='stock_report'),
    path('stock/edit/<int:pk>/', views.product_edit, name='product_edit'),
    path('stock/delete/<int:pk>/', views.product_delete, name='product_delete'),
    path('categories/delete/<int:pk>/', views.category_delete, name='category_delete'),
    
    # Reports
    path('daily-report/', views.daily_report, name='daily_report'),
    path('report/', views.monthly_report, name='monthly_report'),
]

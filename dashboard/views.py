import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from calendar import month_name

from .models import Buyer, Product, Category, Sale, SaleItem
from .forms import BuyerForm, ProductForm, CategoryForm

def dashboard_index(request):
    today = datetime.date.today()
    
    # All sales and calculation of totals
    all_sales = Sale.objects.all()
    total_sales = sum(sale.total_amount for sale in all_sales)
    total_income = all_sales.aggregate(total=Sum('paid'))['total'] or 0
    remaining_due = total_sales - total_income
    
    buyer_count = Buyer.objects.count()
    total_stock = Product.objects.aggregate(total=Sum('stock_qty'))['total'] or 0
    
    # Today's sales (invoice count)
    today_sales = Sale.objects.filter(date=today)
    today_sales_count = today_sales.count()
    
    # Total Expense (Cost of current stock)
    total_expense = sum(p.purchase_price * p.stock_qty for p in Product.objects.all())
    
    # Net Profit: Total sales revenue minus purchase cost of goods sold
    net_profit = sum(
        sum((item.price - item.product.purchase_price) * item.quantity for item in sale.items.all())
        for sale in all_sales
    )
    
    # Recent Sales (limit 5)
    recent_sales = all_sales.order_by('-id')[:5]
    
    # Low stock alert items (stock <= 10)
    low_stock_items = Product.objects.filter(stock_qty__lte=10)
    
    # Chart Data: Last 6 months sales
    chart_labels = []
    chart_values = []
    for i in range(5, -1, -1):
        year = today.year
        month = today.month - i
        if month <= 0:
            month += 12
            year -= 1
        
        label = f"{month_name[month][:3]} {year}"
        chart_labels.append(label)
        
        monthly_sales = Sale.objects.filter(date__year=year, date__month=month)
        total = sum(sale.total_amount for sale in monthly_sales)
        chart_values.append(float(total))

    context = {
        'total_sales': total_sales,
        'total_income': total_income,
        'remaining_due': remaining_due,
        'buyer_count': buyer_count,
        'total_stock': total_stock,
        'today_sales_count': today_sales_count,
        'total_expense': total_expense,
        'net_profit': net_profit,
        'recent_sales': recent_sales,
        'low_stock_items': low_stock_items,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
    }
    return render(request, 'dashboard/dashboard.html', context)

# Buyers CRUD
def buyers_list(request):
    search_query = request.GET.get('search', '')
    if search_query:
        buyers = Buyer.objects.filter(
            Q(name__icontains=search_query) | 
            Q(shop_name__icontains=search_query)
        )
    else:
        buyers = Buyer.objects.all()

    if request.method == 'POST':
        form = BuyerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Buyer added successfully!")
            return redirect('buyers_list')
    else:
        form = BuyerForm()

    context = {
        'buyers': buyers,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard/buyers.html', context)

def buyer_edit(request, pk):
    buyer = get_object_or_404(Buyer, pk=pk)
    if request.method == 'POST':
        form = BuyerForm(request.POST, instance=buyer)
        if form.is_valid():
            form.save()
            messages.success(request, "Buyer updated successfully!")
            return redirect('buyers_list')
    else:
        form = BuyerForm(instance=buyer)
    
    return render(request, 'dashboard/edit_form.html', {
        'form': form,
        'title': 'Edit Buyer',
        'cancel_url': 'buyers_list'
    })

def buyer_delete(request, pk):
    buyer = get_object_or_404(Buyer, pk=pk)
    buyer.delete()
    messages.success(request, "Buyer deleted successfully!")
    return redirect('buyers_list')

# Sales CRUD (POS System)
def sales_list(request):
    search_query = request.GET.get('search', '')
    if search_query:
        sales = Sale.objects.filter(
            Q(buyer__name__icontains=search_query) | 
            Q(buyer__shop_name__icontains=search_query) |
            Q(items__product__name__icontains=search_query)
        ).distinct().order_by('-id')
    else:
        sales = Sale.objects.all().order_by('-id')

    if request.method == 'POST':
        buyer_id = request.POST.get('buyer')
        paid_val = request.POST.get('paid', 0)
        product_ids = request.POST.getlist('product_id[]')
        quantities = request.POST.getlist('quantity[]')
        prices = request.POST.getlist('price[]')
        
        try:
            paid = float(paid_val) if paid_val else 0.0
        except ValueError:
            paid = 0.0
            
        if not buyer_id:
            messages.error(request, "Please select a buyer.")
        elif not product_ids:
            messages.error(request, "Please add at least one product.")
        else:
            # Check stock quantities first
            error = False
            for p_id, qty in zip(product_ids, quantities):
                try:
                    product = Product.objects.get(id=p_id)
                    q = int(qty)
                    if q > product.stock_qty:
                        messages.error(request, f"Insufficient stock for {product.name}. Available: {product.stock_qty}")
                        error = True
                        break
                except (Product.DoesNotExist, ValueError):
                    messages.error(request, "Invalid product or quantity input.")
                    error = True
                    break
            
            if not error:
                try:
                    with transaction.atomic():
                        sale = Sale.objects.create(buyer_id=buyer_id, paid=paid)
                        for p_id, qty, price in zip(product_ids, quantities, prices):
                            product = Product.objects.get(id=p_id)
                            q = int(qty)
                            p = float(price) if price else float(product.sale_price)
                            
                            SaleItem.objects.create(
                                sale=sale,
                                product=product,
                                quantity=q,
                                price=p
                            )
                    messages.success(request, "Sale recorded successfully!")
                    return redirect('sales_list')
                except Exception as e:
                    messages.error(request, f"Error saving sale: {str(e)}")
                    
    context = {
        'sales': sales,
        'search_query': search_query,
        'buyers': Buyer.objects.all(),
        'products': Product.objects.all(),
    }
    return render(request, 'dashboard/sales.html', context)

def sale_edit(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if request.method == 'POST':
        buyer_id = request.POST.get('buyer')
        paid_val = request.POST.get('paid', 0)
        product_ids = request.POST.getlist('product_id[]')
        quantities = request.POST.getlist('quantity[]')
        prices = request.POST.getlist('price[]')
        
        try:
            paid = float(paid_val) if paid_val else 0.0
        except ValueError:
            paid = 0.0
            
        if not buyer_id:
            messages.error(request, "Please select a buyer.")
        elif not product_ids:
            messages.error(request, "Please add at least one product.")
        else:
            original_stocks = {}
            for item in sale.items.all():
                original_stocks[item.product_id] = item.product.stock_qty
                item.product.stock_qty += item.quantity
                
            error = False
            for p_id, qty in zip(product_ids, quantities):
                try:
                    product = Product.objects.get(id=p_id)
                    q = int(qty)
                    available = product.stock_qty
                    if q > available:
                        messages.error(request, f"Insufficient stock for {product.name}. Available: {available}")
                        error = True
                        break
                except (Product.DoesNotExist, ValueError):
                    messages.error(request, "Invalid product or quantity input.")
                    error = True
                    break
            
            if not error:
                try:
                    with transaction.atomic():
                        for item in sale.items.all():
                            item.delete()
                            
                        sale.buyer_id = buyer_id
                        sale.paid = paid
                        sale.save()
                        
                        for p_id, qty, price in zip(product_ids, quantities, prices):
                            product = Product.objects.get(id=p_id)
                            q = int(qty)
                            p = float(price) if price else float(product.sale_price)
                            
                            SaleItem.objects.create(
                                sale=sale,
                                product=product,
                                quantity=q,
                                price=p
                            )
                    messages.success(request, "Sale updated successfully!")
                    return redirect('sales_list')
                except Exception as e:
                    messages.error(request, f"Error updating sale: {str(e)}")
            
    context = {
        'sale': sale,
        'buyers': Buyer.objects.all(),
        'products': Product.objects.all(),
    }
    return render(request, 'dashboard/edit_sale.html', context)

def sale_delete(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    for item in sale.items.all():
        item.delete()
    sale.delete()
    messages.success(request, "Sale invoice deleted successfully!")
    return redirect('sales_list')

# Stock (Products & Categories) CRUD
def stock_report(request):
    search_query = request.GET.get('search', '')
    if search_query:
        products = Product.objects.filter(
            Q(name__icontains=search_query) | 
            Q(category__name__icontains=search_query)
        )
    else:
        products = Product.objects.all()

    if request.method == 'POST':
        if 'add_category' in request.POST:
            category_form = CategoryForm(request.POST)
            if category_form.is_valid():
                category_form.save()
                messages.success(request, "New Category added successfully!")
                return redirect('stock_report')
            else:
                messages.error(request, "Could not add category. It may already exist.")
            form = ProductForm()
        else:
            form = ProductForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Product added successfully!")
                return redirect('stock_report')
            category_form = CategoryForm()
    else:
        form = ProductForm()
        category_form = CategoryForm()

    context = {
        'products': products,
        'categories': Category.objects.all(),
        'form': form,
        'category_form': category_form,
        'search_query': search_query,
    }
    return render(request, 'dashboard/stock.html', context)

def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, "Category deleted successfully!")
    return redirect('stock_report')

def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('stock_report')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'dashboard/edit_form.html', {
        'form': form,
        'title': 'Edit Product',
        'cancel_url': 'stock_report'
    })

def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, "Product deleted successfully!")
    return redirect('stock_report')

# Reports
def daily_report(request):
    selected_date = request.GET.get('date', '')
    
    if selected_date:
        try:
            date_obj = datetime.datetime.strptime(selected_date, '%Y-%m-%d').date()
        except ValueError:
            date_obj = datetime.date.today()
            selected_date = date_obj.strftime('%Y-%m-%d')
    else:
        date_obj = datetime.date.today()
        selected_date = date_obj.strftime('%Y-%m-%d')
        
    daily_sales = Sale.objects.filter(date=date_obj).order_by('-id')
    
    total_sales = sum(sale.total_amount for sale in daily_sales)
    total_deposit = daily_sales.aggregate(total=Sum('paid'))['total'] or 0
    total_due = total_sales - total_deposit
    total_qty_sold = sum(sale.total_quantity for sale in daily_sales)

    context = {
        'daily_sales': daily_sales,
        'selected_date': selected_date,
        'date_obj': date_obj,
        'total_sales': total_sales,
        'total_deposit': total_deposit,
        'total_due': total_due,
        'total_qty_sold': total_qty_sold,
    }
    return render(request, 'dashboard/daily_report.html', context)

def monthly_report(request):
    selected_month = request.GET.get('month', '')
    
    if selected_month:
        try:
            year, month = map(int, selected_month.split('-'))
        except ValueError:
            today = datetime.date.today()
            year, month = today.year, today.month
            selected_month = f"{year}-{month:02d}"
    else:
        today = datetime.date.today()
        year, month = today.year, today.month
        selected_month = f"{year}-{month:02d}"
        
    monthly_sales = Sale.objects.filter(date__year=year, date__month=month).order_by('date')
    
    total_sales = sum(sale.total_amount for sale in monthly_sales)
    total_deposit = monthly_sales.aggregate(total=Sum('paid'))['total'] or 0
    total_due = total_sales - total_deposit
    total_qty_sold = sum(sale.total_quantity for sale in monthly_sales)
    
    month_name_str = f"{month_name[month]} {year}"

    context = {
        'monthly_sales': monthly_sales,
        'selected_month': selected_month,
        'month_name_str': month_name_str,
        'total_sales': total_sales,
        'total_deposit': total_deposit,
        'total_due': total_due,
        'total_qty_sold': total_qty_sold,
    }
    return render(request, 'dashboard/monthly_report.html', context)

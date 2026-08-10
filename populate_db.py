import os
import django
import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'production.settings')
django.setup()

from dashboard.models import Product, Buyer, Category, Sale, SaleItem

def populate():
    print("Populating database with sample stock data...")
    
    # 0. Create Sample Categories
    categories_names = ["Food", "Drinks", "Cosmetics", "Electronics"]
    categories = {}
    for c_name in categories_names:
        c, _ = Category.objects.get_or_create(name=c_name)
        categories[c_name] = c

    # 1. Create Sample Products
    products_data = [
        {"name": "Rice", "category": "Food", "purchase_price": 70, "sale_price": 80, "stock_qty": 120},
        {"name": "Sugar", "category": "Food", "purchase_price": 90, "sale_price": 100, "stock_qty": 8},
        {"name": "Salt", "category": "Food", "purchase_price": 30, "sale_price": 38, "stock_qty": 8},
        {"name": "Soap", "category": "Cosmetics", "purchase_price": 50, "sale_price": 60, "stock_qty": 3},
        {"name": "Oil", "category": "Food", "purchase_price": 180, "sale_price": 200, "stock_qty": 50},
        {"name": "Chips", "category": "Food", "purchase_price": 12, "sale_price": 15, "stock_qty": 200},
        {"name": "Soft Drink", "category": "Drinks", "purchase_price": 20, "sale_price": 25, "stock_qty": 90},
    ]
    
    products = {}
    for p_info in products_data:
        cat_obj = categories[p_info["category"]]
        p, created = Product.objects.get_or_create(
            name=p_info["name"],
            defaults={
                "category": cat_obj,
                "purchase_price": p_info["purchase_price"],
                "sale_price": p_info["sale_price"],
                "stock_qty": p_info["stock_qty"]
            }
        )
        if not created:
            p.category = cat_obj
            p.purchase_price = p_info["purchase_price"]
            p.sale_price = p_info["sale_price"]
            p.stock_qty = p_info["stock_qty"]
            p.save()
        products[p.name] = p
        
    # 2. Create Sample Buyers
    buyers_data = [
        {"name": "Rahim", "shop_name": "Rahim Store", "address": "Dhaka", "phone_number": "01711111111"},
        {"name": "Karim", "shop_name": "Karim Traders", "address": "Rajshahi", "phone_number": "01822222222"},
        {"name": "Hasan", "shop_name": "Hasan Store", "address": "Chittagong", "phone_number": "01933333333"},
    ]
    
    buyers = {}
    for b_info in buyers_data:
        b, created = Buyer.objects.get_or_create(
            phone_number=b_info["phone_number"],
            defaults={
                "name": b_info["name"],
                "shop_name": b_info["shop_name"],
                "address": b_info["address"]
            }
        )
        if not created:
            b.name = b_info["name"]
            b.shop_name = b_info["shop_name"]
            b.address = b_info["address"]
            b.save()
        buyers[b.shop_name] = b
        
    # 3. Create Sample Sales
    sales_data = [
        # Month: July 2026
        {"buyer_shop": "Rahim Store", "product_name": "Rice", "qty": 20, "price": 100, "paid": 1500, "days_ago": 30},
        {"buyer_shop": "Karim Traders", "product_name": "Oil", "qty": 10, "price": 250, "paid": 2500, "days_ago": 28},
        {"buyer_shop": "Hasan Store", "product_name": "Sugar", "qty": 15, "price": 120, "paid": 1000, "days_ago": 24},
        {"buyer_shop": "Rahim Store", "product_name": "Chips", "qty": 50, "price": 15, "paid": 750, "days_ago": 15},
        {"buyer_shop": "Karim Traders", "product_name": "Soft Drink", "qty": 40, "price": 25, "paid": 800, "days_ago": 10},
        {"buyer_shop": "Rahim Store", "product_name": "Rice", "qty": 10, "price": 80, "paid": 500, "days_ago": 0}, # Today
        {"buyer_shop": "Karim Traders", "product_name": "Oil", "qty": 15, "price": 200, "paid": 3000, "days_ago": 0}, # Today
    ]

    Sale.objects.all().delete()
    
    for p in Product.objects.all():
        base_qty = next(item["stock_qty"] for item in products_data if item["name"] == p.name)
        sold_qty = sum(s["qty"] for s in sales_data if s["product_name"] == p.name)
        p.stock_qty = base_qty + sold_qty
        p.save()

    today = datetime.date.today()
    for s_info in sales_data:
        buyer = buyers[s_info["buyer_shop"]]
        product = products[s_info["product_name"]]
        
        sale = Sale.objects.create(
            buyer=buyer,
            paid=s_info["paid"]
        )
        
        SaleItem.objects.create(
            sale=sale,
            product=product,
            quantity=s_info["qty"],
            price=s_info["price"]
        )
        
        if s_info["days_ago"] > 0:
            sale.date = today - datetime.timedelta(days=s_info["days_ago"])
            sale.save()
            
    print("Database populated successfully!")

if __name__ == '__main__':
    populate()

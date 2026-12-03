#!/usr/bin/env python3
"""
Script to add products from assets folder to the database
"""
import os
import sys
from app import app, db, Product

# Product data with descriptions
PRODUCTS_DATA = [
    {
        "name": "Bridal Premium Aesthetic Grey Resin Quran Box",
        "description": "An elegant and premium quality grey resin Quran box set, perfect for special occasions and weddings.",
        "price": 2500,
        "old_price": 3200,
        "stock": 10,
        "category": "Wedding & Bridal",
        "image": "uploads/Bridal Premium Aesthetic Grey Resin Quran Box complete Set.jpeg"
    },
    {
        "name": "Festive Christmas Present Arrangement",
        "description": "Beautiful festive still-life arrangement with decorative resin elements and wrapped presents.",
        "price": 1800,
        "old_price": 2300,
        "stock": 15,
        "category": "Decorative",
        "image": "uploads/festive-still-life-christmas-present-arrangement.jpg"
    },
    {
        "name": "Resin Alphabet Keychain",
        "description": "Charming personalized alphabet resin keychain, available in various colors and styles.",
        "price": 450,
        "old_price": 600,
        "stock": 50,
        "category": "Keychains & Accessories",
        "image": "uploads/Resin Alphabet Keychain.jpeg"
    },
    {
        "name": "Resin Bookmark & Pen Set",
        "description": "Elegant resin bookmark paired with a matching pen set, perfect for book lovers.",
        "price": 750,
        "old_price": 950,
        "stock": 25,
        "category": "Gifts & Sets",
        "image": "uploads/Resin Bookmark & Pen set.jpeg"
    },
    {
        "name": "Resin Flower Preserved Pendant",
        "description": "Beautiful pendant featuring preserved flowers encased in clear resin, handcrafted with care.",
        "price": 850,
        "old_price": 1100,
        "stock": 20,
        "category": "Jewelry & Pendants",
        "image": "uploads/Resin Flower Preserved Pendant.jpeg"
    },
    {
        "name": "Resin Heart Keychain",
        "description": "Adorable heart-shaped resin keychain with beautiful color swirls and finishes.",
        "price": 400,
        "old_price": 550,
        "stock": 60,
        "category": "Keychains & Accessories",
        "image": "uploads/Resin Heart Keychain.jpeg"
    },
    {
        "name": "Resin Mehndi Platter",
        "description": "Decorative resin platter designed for mehndi ceremonies and special occasions, customizable designs.",
        "price": 1200,
        "old_price": 1600,
        "stock": 12,
        "category": "Wedding & Bridal",
        "image": "uploads/Resin Mehndi Platter.jpg"
    },
    {
        "name": "Resin Picture Wall Clock",
        "description": "Modern wall clock with resin art design, perfect for adding a unique touch to any room.",
        "price": 1500,
        "old_price": 2000,
        "stock": 8,
        "category": "Home Decor",
        "image": "uploads/Resin Picture Wall Clock.jpeg"
    },
    {
        "name": "Resin Thumbprint Plaque",
        "description": "Personalized thumbprint plaque made with resin, a meaningful keepsake for families.",
        "price": 950,
        "old_price": 1250,
        "stock": 15,
        "category": "Personalized Gifts",
        "image": "uploads/Resin Thumbprint Plaque.webp"
    },
    {
        "name": "Resin Vase",
        "description": "Stunning decorative resin vase with artistic patterns and vibrant colors.",
        "price": 1100,
        "old_price": 1400,
        "stock": 18,
        "category": "Home Decor",
        "image": "uploads/Resin Vase.jpeg"
    },
    {
        "name": "Resin Wedding Ring Platter & Nikah Pen",
        "description": "Elegant resin platter designed for wedding rings with a matching nikah pen, perfect for ceremonies.",
        "price": 1400,
        "old_price": 1800,
        "stock": 10,
        "category": "Wedding & Bridal",
        "image": "uploads/Resin Wedding Ring Platter & Nikah Pen.jpeg"
    },
    {
        "name": "Velvet Nikah Booklet & Pen",
        "description": "Premium velvet nikah booklet with a beautifully designed pen, ideal for wedding ceremonies.",
        "price": 600,
        "old_price": 850,
        "stock": 20,
        "category": "Wedding & Bridal",
        "image": "uploads/Velvet Nikah Booklet & Pen.jpeg"
    },
    {
        "name": "Wedding Props",
        "description": "Beautiful decorative props for wedding photography and ceremonies, handcrafted with resin.",
        "price": 2200,
        "old_price": 3000,
        "stock": 5,
        "category": "Wedding & Bridal",
        "image": "uploads/Wedding Props.jpeg"
    }
]

def add_products():
    """Add all products to the database"""
    with app.app_context():
        try:
            # Check if products already exist
            existing_count = Product.query.count()
            
            added = 0
            for idx, product_data in enumerate(PRODUCTS_DATA):
                # Check if product with this name already exists
                existing = Product.query.filter_by(name=product_data["name"]).first()
                
                if not existing:
                    product = Product(
                        name=product_data["name"],
                        description=product_data["description"],
                        price=product_data["price"],
                        old_price=product_data.get("old_price"),
                        stock=product_data["stock"],
                        category=product_data["category"],
                        image=product_data["image"],
                        is_active=True,
                        is_featured=(idx < 8)  # Mark first 8 products as featured
                    )
                    db.session.add(product)
                    added += 1
                    status = "[ADDED]" if idx < 8 else "[EXISTS]"
                    print(f"{status} Added: {product_data['name']}")
                else:
                    print(f"[EXISTS] Already exists: {product_data['name']}")
            
            if added > 0:
                db.session.commit()
                print(f"\n[SUCCESS] Added {added} new products to the database!")
            else:
                print("\n[NO_CHANGE] No new products were added (all already exist)")
                
        except Exception as e:
            print(f"\n[ERROR] {str(e)}")
            db.session.rollback()
            sys.exit(1)

if __name__ == "__main__":
    print("Adding products to database...\n")
    add_products()

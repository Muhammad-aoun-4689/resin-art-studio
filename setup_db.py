from app import app, db, User, Product, Order, OrderItem, Cart, CartItem
from werkzeug.security import generate_password_hash
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_tables():
    """Create all database tables."""
    with app.app_context():
        db.create_all()

def setup_admin():
    """Set up the admin user."""
    with app.app_context():
        # Create tables first
        db.create_all()
        
        admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        
        # Check if admin already exists
        admin = User.query.filter_by(email=admin_email, is_admin=True).first()
        
        if not admin:
            # Create new admin user
            admin = User(
                name="Admin User",
                email=admin_email,
                password=generate_password_hash(admin_password),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print(f"Admin user '{admin_email}' created successfully!")
        else:
            print(f"Admin user '{admin_email}' already exists.")
            
        # Create a cart for the admin user
        cart = Cart.query.filter_by(user_id=admin.id).first()
        if not cart:
            cart = Cart(user_id=admin.id)
            db.session.add(cart)
            db.session.commit()
            print("Cart created for admin user.")
            
        return admin

def setup_sample_data():
    """Add some sample data to the database."""
    with app.app_context():
        # Sample products
        products = [
            Product(
                name="Bridal Premium Aesthetic Grey Resin Quran Box",
                description="Exquisite handcrafted resin Quran box with premium aesthetic grey finish. Perfect for special Islamic occasions, weddings, and as a thoughtful gift. Features elegant design with protective casing. Each piece is uniquely crafted with attention to detail.",
                price=89.99,
                stock=12,
                image="Bridal Premium Aesthetic Grey Resin Quran Box complete Set.jpeg",
                category="Religious Items",
                is_featured=True,
                old_price=120.00
            ),
            Product(
                name="Resin Alphabet Keychain",
                description="Personalized resin keychains with individual letters and custom designs. Great for gifting or personal use. Made with high-quality resin and durable hardware. Available in various color options.",
                price=8.99,
                stock=85,
                image="Resin Alphabet Keychain.jpeg",
                category="Accessories",
                is_featured=False
            ),
            Product(
                name="Resin Bookmark & Pen Set",
                description="Elegant resin bookmark paired with a matching pen set. Perfect for book lovers and students. Features smooth resin finish with beautiful designs. Makes a wonderful gift for any occasion.",
                price=16.99,
                stock=45,
                image="Resin Bookmark & Pen set.jpeg",
                category="Stationery",
                is_featured=True
            ),
            Product(
                name="Resin Flower Preserved Pendant",
                description="Beautiful resin pendant with preserved real flowers inside. Each pendant captures the delicate beauty of flowers in clear, durable resin. Comes with an elegant chain. A unique piece of wearable art.",
                price=24.99,
                stock=28,
                image="Resin Flower Preserved Pendant.jpeg",
                category="Jewelry",
                is_featured=True
            ),
            Product(
                name="Resin Heart Keychain",
                description="Adorable heart-shaped resin keychain with vibrant colors and designs. Lightweight and durable, perfect for keys or bags. A sweet gift for loved ones or a treat for yourself.",
                price=7.99,
                stock=120,
                image="Resin Heart Keychain.jpeg",
                category="Accessories"
            ),
            Product(
                name="Resin Mehndi Platter",
                description="Stunning resin platter featuring intricate mehndi design patterns. Perfect for serving sweets and treats during celebrations. Beautiful aesthetic appeal with functional design. Ideal for weddings and festivals.",
                price=34.99,
                stock=18,
                image="Resin Mehndi Platter.jpg",
                category="Home Decor",
                is_featured=True
            ),
            Product(
                name="Resin Picture Wall Clock",
                description="Stylish resin wall clock with modern design and high-quality quartz movement. Add elegance to your home decor while keeping accurate time. Silent, non-ticking mechanism for peaceful ambiance.",
                price=45.99,
                stock=22,
                image="Resin Picture Wall Clock.jpeg",
                category="Home Decor",
                is_featured=True,
                old_price=65.00
            ),
            Product(
                name="Resin Thumbprint Plaque",
                description="Personalized resin thumbprint plaque - a touching keepsake capturing loved ones' fingerprints. Perfect for family memories, gifts, or special events. Custom colors and designs available.",
                price=32.99,
                stock=15,
                image="Resin Thumbprint Plaque.webp",
                category="Personalized Gifts",
                is_featured=False
            ),
            Product(
                name="Resin Vase",
                description="Elegant handcrafted resin vase with smooth finish and modern design. Perfect for fresh or dried flowers. Adds sophisticated style to any room. Available in various sizes and colors.",
                price=38.99,
                stock=24,
                image="Resin Vase.jpeg",
                category="Home Decor",
                is_featured=True
            ),
            Product(
                name="Resin Wedding Ring Platter & Nikah Pen",
                description="Exquisite resin set perfect for Islamic wedding ceremonies. Includes a beautiful ring platter to hold the couple's rings and an elegant Nikah pen. Premium finish with cultural significance.",
                price=59.99,
                stock=14,
                image="Resin Wedding Ring Platter & Nikah Pen.jpeg",
                category="Wedding Items",
                is_featured=True,
                old_price=85.00
            ),
            Product(
                name="Velvet Nikah Booklet & Pen",
                description="Beautiful velvet-finished Islamic Nikah contract booklet paired with an elegant pen. Perfect for wedding ceremonies and special occasions. Premium quality materials with sophisticated design.",
                price=29.99,
                stock=20,
                image="Velvet Nikah Booklet & Pen.jpeg",
                category="Wedding Items",
                is_featured=True
            ),
            Product(
                name="Wedding Props Collection",
                description="Complete collection of resin and decorative wedding props for your special day. Includes various items for decoration, photography, and ceremony setup. Customizable options available.",
                price=149.99,
                stock=8,
                image="Wedding Props.jpeg",
                category="Wedding Items",
                is_featured=True,
                old_price=200.00
            )
        ]
        
        # Add products to database
        for product in products:
            # Check if product already exists
            existing = Product.query.filter_by(name=product.name).first()
            if not existing:
                db.session.add(product)
        
        db.session.commit()
        print(f"Added {len(products)} sample products to the database.")
        
        print("Sample data setup completed successfully!")


if __name__ == "__main__":
    print("Setting up database...")
    with app.app_context():
        create_tables()
        admin = setup_admin()
        setup_sample_data()
    print("\nSetup complete!")
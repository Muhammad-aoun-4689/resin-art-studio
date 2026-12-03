from flask import Flask, render_template, send_file, session, request, flash, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail
import os
from functools import wraps
from datetime import datetime
from dotenv import load_dotenv
from collections import defaultdict
from werkzeug.utils import secure_filename
import uuid
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

# Load environment variables
load_dotenv()

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static/uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

def allowed_image_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

# Admin configuration
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME')
ADMIN_EMAIL = os.getenv('ADMIN_EMAIL')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD')

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
mail = Mail()

# Create the Flask app
app = Flask(__name__, template_folder='src/templates', static_folder='static', static_url_path='/static')
# App configuration
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'resinart.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

# Email configuration
app.config.update(
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USERNAME=os.getenv('MAIL_USERNAME'),
    MAIL_PASSWORD=os.getenv('MAIL_PASSWORD'),
    MAIL_DEFAULT_SENDER=os.getenv('MAIL_DEFAULT_SENDER')
)

# Initialize extensions with the app
db.init_app(app)
migrate.init_app(app, db)
mail.init_app(app)

# Constants
LOW_STOCK_LIMIT = 5

# ================== MODELS ==================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    description = db.Column(db.Text)
    price = db.Column(db.Float)
    old_price = db.Column(db.Float, nullable=True)
    stock = db.Column(db.Integer)
    image = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_featured = db.Column(db.Boolean, default=False)
    category = db.Column(db.String(100), default='Uncategorized')

class ProductImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    filename = db.Column(db.String(200))

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(50), unique=True)
    user_id = db.Column(db.Integer)
    total = db.Column(db.Float)
    payment_method = db.Column(db.String(50), default="Simulated")
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Customer Details
    first_name = db.Column(db.String(120))
    last_name = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    country = db.Column(db.String(100))
    city = db.Column(db.String(100))
    address = db.Column(db.String(255))
    apartment = db.Column(db.String(255))
    postal_code = db.Column(db.String(20))
    shipping_charge = db.Column(db.Float, default=0)
    special_instructions = db.Column(db.Text)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(50))
    product_name = db.Column(db.String(120))
    price = db.Column(db.Float)
    quantity = db.Column(db.Integer)

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey("cart.id"))
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    quantity = db.Column(db.Integer)

with app.app_context():
    db.create_all()

# ================== HELPER ==================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin'):
            flash('Please log in as admin to access this page', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ================== SERVE CSS FROM DIST ==================
@app.route("/dist/output.css")
def serve_output_css():
    return send_file(os.path.join(BASE_DIR, "dist/output.css"), mimetype="text/css")



# ================== STORE ROUTES ==================
@app.route("/")
def index():
    featured_products = Product.query.filter_by(is_active=True, is_featured=True).limit(8).all()
    return render_template("index.html", featured_products=featured_products)

@app.route("/products")
def products():
    all_products = Product.query.filter_by(is_active=True).all()
    grouped_products = defaultdict(list)
    for product in all_products:
        grouped_products[product.category].append(product)
    return render_template("products.html", grouped_products=grouped_products)

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    related_products = Product.query.filter(
        Product.category == product.category,
        Product.id != product.id,
        Product.is_active == True
    ).limit(4).all()
    return render_template("product-detail.html", product=product, related_products=related_products)

# ================== CART ROUTES ==================
@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):
    if "cart" not in session:
        session["cart"] = {}

    product = Product.query.get_or_404(product_id)
    if product.stock <= 0:
        flash("Out of stock", "error")
        return redirect("/products")

    try:
        qty = max(1, int(request.args.get("qty", 1)))
    except (TypeError, ValueError):
        qty = 1

    cart = session.get("cart", {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        cart[product_id_str] = min(cart[product_id_str] + qty, product.stock)
    else:
        cart[product_id_str] = min(qty, product.stock)

    session["cart"] = cart
    session.modified = True

    if request.args.get("json") == "1":
        return jsonify({"success": True, "quantity": cart[product_id_str]})
    flash("Product added to cart", "success")
    return redirect("/cart")

@app.route("/remove-from-cart/<int:product_id>")
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        del cart[product_id_str]
        session["cart"] = cart
        session.modified = True

    if request.args.get("json") == "1":
        return jsonify({"success": True})
    flash("Item removed from cart", "success")
    return redirect("/cart")

@app.route("/decrease-cart/<int:product_id>", methods=["GET"])
def decrease_cart(product_id):
    cart = session.get("cart", {})
    product_id_str = str(product_id)
    
    product = Product.query.get_or_404(product_id)
    
    if product_id_str in cart:
        if cart[product_id_str] > 1:
            cart[product_id_str] -= 1
        # If quantity becomes 0, don't remove it yet - let user manually remove
        session["cart"] = cart
        session.modified = True
    
    return jsonify({
        "quantity": cart.get(product_id_str, 0),
        "price": product.price
    })

@app.route("/get-cart-count")
def get_cart_count():
    cart = session.get("cart", {})
    count = sum(cart.values()) if cart else 0
    return {"count": count}

@app.route("/cart")
def cart_view():
    cart = session.get("cart", {})
    items = []
    total = 0
    
    for product_id_str, quantity in cart.items():
        product = Product.query.get(int(product_id_str))
        if product:
            qty = min(quantity, product.stock)
            total += product.price * qty
            items.append({"product": product, "quantity": qty})
    
    return render_template("cart.html", items=items, total=total)

# ================== CHECKOUT ROUTES ==================
# ================== SHIPPING RATES BY CITY ==================
SHIPPING_RATES = {
    "Karachi": 300,
    "Lahore": 280,
    "Islamabad": 350,
    "Rawalpindi": 320,
    "Faisalabad": 320,
    "Multan": 340,
    "Peshawar": 380,
    "Quetta": 450,
    "Hyderabad": 310,
    "Gujranwala": 300,
    "Sialkot": 330,
    "Sargodha": 330,
    "Bahawalpur": 360,
    "Other": 400
}

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("Cart is empty", "error")
        return redirect("/cart")

    # Calculate total and get items for display
    total = 0
    items = []
    for product_id_str, quantity in cart.items():
        product = Product.query.get(int(product_id_str))
        if not product:
            flash(f"Product not found", "error")
            return redirect("/cart")
        
        total += product.price * quantity
        items.append({'product': product, 'quantity': quantity})

    if request.method == "POST":
        items_to_process = []
        city = request.form.get("city", "Other")
        shipping_charge = SHIPPING_RATES.get(city, 400)
        
        for product_id_str, quantity in cart.items():
            product = Product.query.get(int(product_id_str))
            if not product:
                flash(f"Product not found", "error")
                return redirect("/cart")
            
            if quantity > product.stock:
                flash(f"Not enough stock for {product.name}", "error")
                return redirect("/cart")
            
            items_to_process.append((product, quantity))
        
        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        payment_method = request.form.get("payment_method", "Simulated")
        final_total = total + shipping_charge
        
        # Capture all customer details
        order = Order(
            order_id=order_id,
            user_id=0,
            total=final_total,
            payment_method=payment_method,
            first_name=request.form.get("first_name"),
            last_name=request.form.get("last_name"),
            email=request.form.get("email"),
            phone=request.form.get("phone"),
            country=request.form.get("country"),
            city=city,
            address=request.form.get("address"),
            apartment=request.form.get("apartment"),
            postal_code=request.form.get("postal_code"),
            shipping_charge=shipping_charge,
            special_instructions=request.form.get("special_instructions", "")
        )
        db.session.add(order)

        for product, qty in items_to_process:
            db.session.add(OrderItem(order_id=order_id, product_name=product.name, price=product.price, quantity=qty))
            product.stock -= qty

        session["cart"] = {}
        session.modified = True
        db.session.commit()

        session["current_order"] = order_id

        if payment_method == "JazzCash":
            return redirect(url_for("jazzcash_payment", order_id=order_id))
        elif payment_method == "Easypaisa":
            return redirect(url_for("easypaisa_payment", order_id=order_id))
        else:
            return redirect("/payment-pending")

    return render_template("checkout.html", total=total, items=items, shipping_rates=SHIPPING_RATES)

# ================== PAYMENT ROUTES ==================
@app.route("/jazzcash/<order_id>")
def jazzcash_payment(order_id):
    flash("Redirected to JazzCash (simulated)")
    return redirect("/payment-success")

@app.route("/easypaisa/<order_id>")
def easypaisa_payment(order_id):
    flash("Redirected to Easypaisa (simulated)")
    return redirect("/payment-success")

@app.route("/payment-success")
def payment_success():
    order = Order.query.filter_by(order_id=session.get("current_order")).first()
    if order:
        order.status = "Paid"
        db.session.commit()
    return render_template("payment-success.html")

@app.route("/payment-pending")
def payment_pending():
    return render_template("payment-pending.html")

@app.route("/payment-failed")
def payment_failed():
    return render_template("payment-failed.html")

# ================== ADMIN ==================
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    # Get recent orders
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    
    # Get order stats
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total)).scalar() or 0
    pending_orders = Order.query.filter_by(status="Pending").count()
    completed_orders = Order.query.filter_by(status="Completed").count()
    total_items_sold = db.session.query(db.func.sum(OrderItem.quantity)).scalar() or 0
    avg_order_value = round(total_revenue / total_orders) if total_orders else 0
    
    # Get low stock products
    low_stock_products = Product.query.filter(Product.stock < LOW_STOCK_LIMIT).all()

    # Prepare data for charts
    orders_by_month = [0] * 12
    revenue_by_month = [0] * 12
    for order in Order.query.all():
        if order.created_at:  # Ensure created_at exists
            month = order.created_at.month - 1  # Convert to 0-based index
            orders_by_month[month] += 1
            revenue_by_month[month] += float(order.total) if order.total else 0

    # Convert orders to a list of dicts for JSON serialization
    orders_data = [{
        'id': order.id,
        'order_id': order.order_id,
        'customer_name': f"{order.first_name or ''} {order.last_name or ''}".strip() or "Guest",
        'total': float(order.total) if order.total else 0,
        'payment_method': order.payment_method,
        'status': order.status,
        'created_at': order.created_at.isoformat() if order.created_at else None
    } for order in recent_orders]

    low_stock_data = [{
        'id': product.id,
        'name': product.name,
        'stock': product.stock
    } for product in low_stock_products]

    return render_template(
        "admin-dashboard.html",
        recent_orders=recent_orders,
        orders=orders_data,
        total_orders=total_orders,
        total_revenue=total_revenue,
        total_items_sold=total_items_sold,
        avg_order_value=avg_order_value,
        pending_orders=pending_orders,
        completed_orders=completed_orders,
        low_stock_products=low_stock_products,
        low_stock_data=low_stock_data,
        orders_by_month=orders_by_month,
        revenue_by_month=revenue_by_month
    )

@app.route("/admin/order/<order_id>")
@admin_required
def admin_order_detail(order_id):
    order = Order.query.filter_by(order_id=order_id).first()
    if not order:
        flash("Order not found", "error")
        return redirect("/admin/dashboard")
    
    items = OrderItem.query.filter_by(order_id=order_id).all()
    return render_template("admin-order-detail.html", order=order, items=items)

@app.route("/admin/product/add", methods=["GET","POST"])
@admin_required
def admin_add_product():
    if request.method == "POST":
        try:
            price = float(request.form["price"])
            stock = int(request.form["stock"])
        except (KeyError, ValueError):
            flash("Price and stock must be valid numbers", "error")
            return render_template("admin-product-form.html", action="Add")

        image_file = request.files.get("image")
        image_path = None

        if image_file and image_file.filename != '':
            if not allowed_image_file(image_file.filename):
                flash("Invalid image type. Allowed: png, jpg, jpeg, gif, webp", "error")
                return render_template("admin-product-form.html", action="Add")

            # Ensure the uploads directory exists
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

            # Generate a secure, unique filename and save the file
            filename = f"{uuid.uuid4().hex}_{secure_filename(image_file.filename)}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(filepath)

            # Store the relative path in the database
            image_path = f"uploads/{filename}"

        product = Product(
            name=request.form["name"],
            description=request.form["description"],
            price=price,
            stock=stock,
            image=image_path,  # This will be None if no image was uploaded
            category=request.form.get("category", "Uncategorized")
        )
        db.session.add(product)
        db.session.commit()
        flash("Product added", "success")
        return redirect("/admin/dashboard")
    return render_template("admin-product-form.html", action="Add")

# ================== INVOICE ==================
@app.route("/invoice/<order_id>")
def invoice(order_id):
    if not session.get("admin") and session.get("current_order") != order_id:
        flash("You are not authorized to view this invoice", "error")
        return redirect(url_for("index"))

    order = Order.query.filter_by(order_id=order_id).first_or_404()
    items = OrderItem.query.filter_by(order_id=order_id).all()
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], f"invoice_{order_id}.pdf")
    c = canvas.Canvas(file_path, pagesize=A4)
    c.drawString(50, 800, f"Invoice: {order_id}")
    y = 760
    for item in items:
        c.drawString(50, y, f"{item.product_name} x{item.quantity} - {item.price}")
        y -= 20
    c.drawString(50, y-20, f"Total: {order.total}")
    c.save()
    return send_file(file_path, as_attachment=True)

# ================== AUTH ==================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Admin login route"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Check admin credentials
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["user_id"] = 0  # fake admin ID
            session["admin"] = True
            flash("Admin logged in successfully", "success")
            return redirect("/admin/dashboard")
        else:
            flash("Invalid username or password", "error")
            return redirect(url_for("admin_login"))

    return render_template("admin-login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("index"))

@app.route("/admin/change-password", methods=["GET", "POST"])
@admin_required
def admin_change_password():
    """Change admin password"""
    if request.method == "POST":
        current_password = request.form.get("current_password")
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")
        
        if current_password != ADMIN_PASSWORD:
            flash("Current password is incorrect", "error")
            return redirect(url_for("admin_change_password"))
        
        if not new_password or len(new_password) < 6:
            flash("New password must be at least 6 characters", "error")
            return redirect(url_for("admin_change_password"))
        
        if new_password != confirm_password:
            flash("Passwords do not match", "error")
            return redirect(url_for("admin_change_password"))
        
        flash("Password change functionality - update .env file manually", "info")
        return redirect("/admin/dashboard")
    
    return render_template("admin-change-password.html")

@app.route("/admin/logout")
def admin_logout():
    """Admin logout"""
    session.clear()
    flash("Admin logged out successfully", "success")
    return redirect(url_for("admin_login"))

# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)

# Export models for setup_db.py
__all__ = ["app", "db", "User", "Product", "Order", "OrderItem", "Cart", "CartItem"]

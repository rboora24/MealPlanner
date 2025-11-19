
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
    UserMixin,
)

# -------------------------------------------------
# App configuration
# -------------------------------------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = "change-me-in-production"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mealplanner.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"


# -------------------------------------------------
# Models
# -------------------------------------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    display_name = db.Column(db.String(50), nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    recipes = db.relationship("Recipe", backref="author", lazy=True)
    cart_items = db.relationship("CartItem", backref="user", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text, nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    carbs = db.Column(db.Integer, nullable=True)
    fat = db.Column(db.Integer, nullable=True)
    ingredients = db.Column(db.Text, nullable=True)  # could hold JSON string

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)


class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    quantity = db.Column(db.Integer, default=1)

    product = db.relationship("Product")


# -------------------------------------------------
# Helper functions
# -------------------------------------------------
def create_demo_data():
    """Create a couple of demo recipes and products if tables are empty."""
    if Recipe.query.first() is None:
        demo_recipe_1 = Recipe(
            title="Simple Oats Bowl",
            description="Oats with berries and honey.",
            calories=350,
            carbs=50,
            fat=8,
            ingredients="oats, milk, berries, honey",
        )
        demo_recipe_2 = Recipe(
            title="Grilled Chicken Salad",
            description="Chicken breast with mixed greens and olive oil dressing.",
            calories=420,
            carbs=10,
            fat=15,
            ingredients="chicken breast, salad leaves, tomato, cucumber, olive oil",
        )
        db.session.add_all([demo_recipe_1, demo_recipe_2])

    if Product.query.first() is None:
        products = [
            Product(name="Rolled Oats 1kg", category="Grains", price=2.99, stock=50),
            Product(name="Frozen Mixed Berries", category="Fruit", price=3.49, stock=40),
            Product(name="Chicken Breast (pack)", category="Protein", price=4.99, stock=30),
            Product(name="Olive Oil 500ml", category="Oil", price=5.99, stock=20),
            Product(name="Salad Mix", category="Vegetables", price=1.99, stock=25),
        ]
        db.session.add_all(products)

    db.session.commit()


# -------------------------------------------------
# Routes
# -------------------------------------------------

@app.route("/api/products")
def api_products():
    """Return all products as JSON for use by client-side code."""
    products = Product.query.all()
    data = [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "stock": p.stock,
        }
        for p in products
    ]
    return jsonify(data)


@app.route("/api/cart/summary")
def api_cart_summary():
    """Return a tiny JSON summary of the current cart.

    This is used by the JavaScript code to show a small cart indicator
    and is also cached in localStorage to demonstrate basic offline support.
    """
    if not current_user.is_authenticated:
        return jsonify({"items": 0, "total": 0.0})

    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_items = sum(item.quantity for item in items)
    total_price = sum(item.product.price * item.quantity for item in items)
    return jsonify({"items": int(total_items), "total": float(total_price)})

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        display_name = request.form.get("display_name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")

        if not (display_name and email and password and confirm):
            flash("Please fill in all fields.", "danger")
            return redirect(url_for("register"))

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("An account with that email already exists.", "warning")
            return redirect(url_for("register"))

        user = User(email=email, display_name=display_name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    recipes = Recipe.query.all()
    return render_template("dashboard.html", recipes=recipes)


@app.route("/recipes")
@login_required
def recipes():
    all_recipes = Recipe.query.all()
    return render_template("recipes.html", recipes=all_recipes)


@app.route("/supermarket")
@login_required
def supermarket():
    products = Product.query.all()
    return render_template("supermarket.html", products=products)


@app.route("/cart")
@login_required
def cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in items)
    return render_template("cart.html", items=items, total=total)


@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)

    cart_item = CartItem.query.filter_by(
        user_id=current_user.id, product_id=product.id
    ).first()

    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(user_id=current_user.id, product_id=product.id, quantity=1)
        db.session.add(cart_item)

    db.session.commit()
    flash(f"Added {product.name} to your cart.", "success")
    return redirect(url_for("supermarket"))


@app.route("/remove_from_cart/<int:item_id>", methods=["POST"])
@login_required
def remove_from_cart(item_id):
    item = CartItem.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        flash("You cannot modify another user's cart.", "danger")
        return redirect(url_for("cart"))

    db.session.delete(item)
    db.session.commit()
    flash("Item removed from cart.", "info")
    return redirect(url_for("cart"))


# -------------------------------------------------
# CLI helper
# -------------------------------------------------
@app.cli.command("init-db")
def init_db_command():
    """Initialise the database and create demo content."""
    db.create_all()
    create_demo_data()
    print("Database initialised with demo data.")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_demo_data()
    app.run(debug=True)

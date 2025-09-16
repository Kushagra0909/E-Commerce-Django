from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login,logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Product, Order
from django.http import JsonResponse

# Landing Page (Stylish)
def landing(request):
    return render(request, "store/landing.html")

# --- Main Page / Product List ---
def product_list(request):
    products = Product.objects.all()
    return render(request, "store/product_list.html", {"products": products})

# --- Product Detail Page ---
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})

# --- Orders (require login) ---
@login_required(login_url='login')
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "store/order_list.html", {"orders": orders})

@login_required(login_url='login')
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})

# --- Add to Cart (require login) ---
@login_required(login_url='login')
def add_to_cart(request, pk):
    # TODO: implement cart logic
    return redirect('product_list')

# --- Signup ---
def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("product_list")
    else:
        form = UserCreationForm()
    return render(request, "store/signup.html", {"form": form})

# --- Login ---
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("product_list")
    else:
        form = AuthenticationForm()
    return render(request, "store/login.html", {"form": form})


def _get_cart(request):
    """Retrieve cart from session."""
    return request.session.get("cart", {})

def _save_cart(request, cart):
    """Save cart to session."""
    request.session["cart"] = cart
    request.session.modified = True

# ---- Views ----
def add_to_cart(request, product_id):
    """Add product to cart and return to same page."""
    product = get_object_or_404(Product, id=product_id)
    cart = _get_cart(request)
    product_id_str = str(product_id)

    if product_id_str not in cart:
        cart[product_id_str] = {
            "name": product.name,
            "price": float(product.price),
            "quantity": 1,
            "description": product.description,
            "image": product.image.url
        }
    else:
        cart[product_id_str]["quantity"] += 1

    _save_cart(request, cart)

    # Redirect back to product page (or wherever you want)
    return redirect(request.META.get('HTTP_REFERER', '/'))

def update_cart(request, product_id, action):
    """AJAX: Increase, decrease, or remove product from cart."""
    cart = _get_cart(request)
    product_id_str = str(product_id)

    if product_id_str in cart:
        if action == "increase":
            cart[product_id_str]["quantity"] += 1
        elif action == "decrease":
            cart[product_id_str]["quantity"] -= 1
            if cart[product_id_str]["quantity"] <= 0:
                del cart[product_id_str]
        elif action == "remove":
            del cart[product_id_str]

    # Recalculate subtotal and total
    for item in cart.values():
        item["subtotal"] = item["price"] * item["quantity"]

    total = sum(item["subtotal"] for item in cart.values())
    cart_count = sum(item["quantity"] for item in cart.values())
    _save_cart(request, cart)

    return JsonResponse({
        "success": True,
        "cart_count": cart_count,
        "total": total,
        "quantity": cart.get(product_id_str, {}).get("quantity", 0),
        "subtotal": cart.get(product_id_str, {}).get("subtotal", 0)
    })

def view_cart(request):
    cart = request.session.get("cart", {})  # get cart from session, default empty dict
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity
        total += subtotal
        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal
        })

    context = {
        "cart_items": cart_items,
        "total": total
    }
    return render(request, "cart.html", context)

def checkout(request):
    cart = request.session.get("cart", {})

    # Calculate total
    total = sum(item["price"] * item["quantity"] for item in cart.values())

    return render(request, "checkout.html", {
        "cart_items": cart,
        "total": total
    })


def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})
    cart.pop(str(product_id), None)
    request.session["cart"] = cart
    return redirect('view_cart')
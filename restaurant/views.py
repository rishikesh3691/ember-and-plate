import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction

from .models import MenuItem, Category, Order, OrderItem


# ── Helpers ──────────────────────────────────────────────────────────────────

def get_cart(request):
    """Return the cart dict stored in session; keys are str(item_id)."""
    return request.session.get('cart', {})


def save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def cart_totals(cart_data):
    """Given cart dict {str_id: qty}, fetch items and return (items_list, total)."""
    if not cart_data:
        return [], Decimal('0')
    ids = [int(k) for k in cart_data.keys()]
    items = MenuItem.objects.filter(id__in=ids, is_available=True)
    cart_items = []
    total = Decimal('0')
    for item in items:
        qty = cart_data.get(str(item.id), 0)
        subtotal = item.price * qty
        total += subtotal
        cart_items.append({'item': item, 'qty': qty, 'subtotal': subtotal})
    return cart_items, total


# ── Public pages ─────────────────────────────────────────────────────────────

def index(request):
    """Landing / hero page."""
    popular = MenuItem.objects.filter(is_available=True, is_popular=True)[:6]
    categories = Category.objects.all()
    return render(request, 'restaurant/index.html', {
        'popular_items': popular,
        'categories': categories,
    })


def menu(request):
    """Full menu — filterable by category."""
    categories = Category.objects.prefetch_related('items').all()
    selected_cat = request.GET.get('category', 'all')

    if selected_cat == 'all':
        items = MenuItem.objects.filter(is_available=True).select_related('category')
    else:
        items = MenuItem.objects.filter(
            is_available=True, category__id=selected_cat
        ).select_related('category')

    cart = get_cart(request)
    cart_item_count = sum(cart.values())

    return render(request, 'restaurant/menu.html', {
        'categories': categories,
        'items': items,
        'selected_cat': selected_cat,
        'cart_item_count': cart_item_count,
    })


# ── Auth ──────────────────────────────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('menu')

    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        if not username or not email or not password:
            error = 'All fields are required.'
        elif password != password2:
            error = 'Passwords do not match.'
        elif len(password) < 6:
            error = 'Password must be at least 6 characters.'
        elif User.objects.filter(username=username).exists():
            error = 'Username already taken.'
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('menu')

    return render(request, 'restaurant/signup.html', {'error': error})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('menu')

    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'menu')
            return redirect(next_url)
        error = 'Invalid username or password.'

    return render(request, 'restaurant/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('index')


# ── Cart ──────────────────────────────────────────────────────────────────────

def cart(request):
    cart_data = get_cart(request)
    cart_items, total = cart_totals(cart_data)
    return render(request, 'restaurant/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


@require_POST
def cart_add(request, item_id):
    """Add 1 of an item to the cart. Returns JSON."""
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    cart = get_cart(request)
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    save_cart(request, cart)
    total_items = sum(cart.values())
    return JsonResponse({'success': True, 'cart_count': total_items, 'item_qty': cart[key]})


@require_POST
def cart_update(request, item_id):
    """Set the quantity of an item (qty=0 removes it). Returns JSON."""
    try:
        qty = int(request.POST.get('qty', 0))
    except ValueError:
        qty = 0
    cart = get_cart(request)
    key = str(item_id)
    if qty <= 0:
        cart.pop(key, None)
    else:
        cart[key] = qty
    save_cart(request, cart)
    _, total = cart_totals(cart)
    return JsonResponse({'success': True, 'cart_count': sum(cart.values()), 'total': str(total)})


@require_POST
def cart_remove(request, item_id):
    cart = get_cart(request)
    cart.pop(str(item_id), None)
    save_cart(request, cart)
    _, total = cart_totals(cart)
    return JsonResponse({'success': True, 'cart_count': sum(cart.values()), 'total': str(total)})


def cart_count(request):
    cart = get_cart(request)
    return JsonResponse({'count': sum(cart.values())})


# ── Checkout & Orders ─────────────────────────────────────────────────────────

@login_required
def checkout(request):
    cart_data = get_cart(request)
    cart_items, total = cart_totals(cart_data)

    if not cart_items:
        return redirect('menu')

    error = None
    if request.method == 'POST':
        address = request.POST.get('address', '').strip()
        phone = request.POST.get('phone', '').strip()
        instructions = request.POST.get('instructions', '').strip()

        if not address:
            error = 'Delivery address is required.'
        elif not phone:
            error = 'Phone number is required.'
        else:
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    delivery_address=address,
                    phone=phone,
                    special_instructions=instructions,
                    total_price=total,
                    status='confirmed',
                )
                for entry in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        menu_item=entry['item'],
                        quantity=entry['qty'],
                        unit_price=entry['item'].price,
                    )
            # Clear cart after successful order
            save_cart(request, {})
            return redirect('order_confirm', order_id=order.id)

    return render(request, 'restaurant/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'error': error,
    })


@login_required
def order_confirm(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'restaurant/order_confirm.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__menu_item')
    return render(request, 'restaurant/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'restaurant/order_detail.html', {'order': order})

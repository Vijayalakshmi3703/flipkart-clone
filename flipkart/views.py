
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import (
    Category, Product, Cart, CartItem,
    Address, Order, OrderItem, Payment
)
from django.db import transaction

def home(request):

    categories = Category.objects.all()
    products = Product.objects.all()

    return render(request, 'index.html', {
        'categories': categories,
        'products': products
    })


def product_list(request):

    categories = Category.objects.all()

    products = Product.objects.all().select_related('category')

    search = request.GET.get('search')
    category_id = request.GET.get('category')

    if search:
        products = products.filter(
            Q(product_name__icontains=search) |
            Q(brand__icontains=search) |
            Q(description__icontains=search)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, 'product_list.html', {
        'categories': categories,
        'products': products,
        'search': search,
        'selected_category': category_id
    })

def product_details(request, id):
    product = get_object_or_404(Product, id=id)

    return render(request, 'product_details.html', {
        'product': product
    })

def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration successful. Please login.")
        return redirect('login')

    return render(request, 'register.html')


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


def user_logout(request):

    if request.method == 'POST':
        logout(request)

    return redirect('home')



@login_required(login_url='login')
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')



@login_required(login_url='login')
def cart(request):
    cart_obj, created = Cart.objects.get_or_create(user=request.user)

    cart_items = CartItem.objects.filter(
        cart=cart_obj
    ).select_related('product')

    total = 0

    for item in cart_items:
        item.subtotal = item.product.price * item.quantity
        total += item.subtotal

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

def product_details(request, id):
    product = get_object_or_404(Product, id=id)

    print("PRODUCT ID:", product.id)
    print("PRODUCT NAME:", product.product_name)
    print("PRODUCT PRICE:", product.price)

    return render(request, 'product_details.html', {
        'product': product
    })


@login_required(login_url='login')
def update_cart(request, id):
    if request.method == 'POST':
        cart_item = get_object_or_404(
            CartItem,
            id=id,
            cart__user=request.user
        )

        action = request.POST.get('action')

        if action == 'increase':
            cart_item.quantity += 1

        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1

        cart_item.save()

    return redirect('cart')


@login_required(login_url='login')
def remove_from_cart(request, id):
    if request.method == 'POST':
        cart_item = get_object_or_404(
            CartItem,
            id=id,
            cart__user=request.user
        )
        cart_item.delete()

    return redirect('cart')

@login_required(login_url='login')
def checkout(request):

    cart_obj = get_object_or_404(Cart, user=request.user)

    cart_items = CartItem.objects.filter(
        cart=cart_obj
    ).select_related('product')

    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('cart')

    total = 0

    for item in cart_items:
        item.subtotal = item.product.price * item.quantity
        total += item.subtotal

    if request.method == 'POST':

        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address_text = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        payment_method = request.POST.get('payment_method')

        if not all([full_name, phone, address_text, city, pincode]):
            messages.error(request, "Please fill all delivery details!")
            return redirect('checkout')

        with transaction.atomic():

            address = Address.objects.create(
                user=request.user,
                name=full_name,
                mobile=phone,
                address=address_text,
                city=city,
                state='Tamil Nadu',
                pincode=pincode,
                address_type='Home'
            )

            order = Order.objects.create(
                user=request.user,
                address=address,
                total_amount=total
            )

            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price,
                    subtotal=item.subtotal
                )

            Payment.objects.create(
                order=order,
                payment_method=payment_method,
                payment_status='Pending'
            )

            cart_items.delete()

        messages.success(request, "Your order placed successfully!")

        return redirect('order_success', id=order.id)

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required(login_url='login')
def order_success(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    return render(request, 'order_success.html', {
        'order': order
    })
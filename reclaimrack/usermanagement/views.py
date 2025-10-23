from django.shortcuts import render

# Create your views here.
def index(request):
    advertisements = Advertisement.objects.all().order_by('-created_at')
    return render(request, 'index.html', {'advertisements': advertisements})


def about(request):
    return render(request, 'about.html')
def services(request):
    return render(request, 'services.html')


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, LoginForm
from .models import Register

def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.user_type = 'user'  # only normal users register here
            user.save()
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('login')
        else:
            print(form.errors) 
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                request.session['username'] = user.username
                request.session['ut'] = user.user_type

                messages.success(request, f"Welcome, {request.user.username}!")

                # Redirect based on user type
               
               
                return redirect('/')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    request.session.flush()
    messages.success(request, "You have been logged out successfully!")
    return redirect('login')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product
from .forms import ProductForm
from django.contrib import messages

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.user = request.user
            product.save()
            messages.success(request, "Product added successfully!")
            return redirect('my_products')
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})

@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('my_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'edit_product.html', {'form': form})

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, user=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully!")
        return redirect('my_products')
    return render(request, 'delete_product.html', {'product': product})

@login_required
def my_products(request):
    products = Product.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_products.html', {'products': products})



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Product, Category, Order, Wishlist, Cart
from .forms import OrderForm, CategoryForm
from django.shortcuts import render
from django.db.models import Q
from .models import Product, Category

def all_products(request):
    query = request.GET.get('q', '')  # search query
    category_id = request.GET.get('category', '')  # selected category

    products = Product.objects.select_related('category', 'user').all().order_by('-created_at')
    categories = Category.objects.all()  # all categories for dropdown

    # Filter by search query
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    # Filter by selected category
    if category_id:
        products = products.filter(category_id=category_id)

    context = {
        'products': products,
        'categories': categories,
        'selected_category': category_id,
        'search_query': query,
    }
    return render(request, 'all_products.html', context)


@login_required
def order_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.buyer = request.user
            order.product = product
            order.save()
            return redirect('my_orders')
    else:
        form = OrderForm()
    return render(request, 'order_product.html', {'form': form, 'product': product})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})




@login_required
def manage_categories(request):
    if not request.user.is_superuser:
        return redirect('all_products')  # Only admin

    categories = Category.objects.all()

    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_categories')
    else:
        form = CategoryForm()

    return render(request, 'manage_categories.html', {'categories': categories, 'form': form})


@login_required
def edit_category(request, category_id):
    if not request.user.is_superuser:
        return redirect('all_products')

    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('manage_categories')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'category_form.html', {'form': form, 'title': 'Edit Category'})


@login_required
def delete_category(request, category_id):
    if not request.user.is_superuser:
        return redirect('all_products')

    category = get_object_or_404(Category, id=category_id)
    category.delete()
    return redirect('manage_categories')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Wishlist, Cart, Product
from django.db.models import F

from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Cart, Wishlist, Product

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('all_products')  # or 'cart' page

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
   
    return redirect('all_products')

# View Wishlist
@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product', 'product__category')
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})

# views.py
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Wishlist

@login_required
def remove_from_wishlist(request, pk):
    wishlist_item = get_object_or_404(Wishlist, id=pk, user=request.user)
    wishlist_item.delete()
    return redirect('wishlist_view')

def buy_now_from_wishlist(request, product_id):
    """
    Directly place an order from wishlist.
    """
    product = get_object_or_404(Product, id=product_id)
    Order.objects.create(user=request.user, product=product, quantity=1)
    messages.success(request, f"You purchased {product.name} successfully!")
    Wishlist.objects.filter(user=request.user, product=product).delete()
    return redirect('orders_view')
# View Cart
from django.shortcuts import render, get_object_or_404, redirect
from .models import Cart
def cart_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    cart_items = Cart.objects.filter(user=request.user)
    total_amount = sum(item.total_price for item in cart_items)

    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
    }
    return render(request, 'cart.html', context)
# Update Cart Quantity
@login_required
def update_cart(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        if qty < 1:
            cart_item.delete()
        else:
            cart_item.quantity = qty
            cart_item.save()
    return redirect('cart_view')

# Remove from Cart
@login_required
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    cart_item.delete()
    return redirect('cart_view')


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def my_account(request):
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user)
    return render(request, 'my_account.html', {'user': user, 'profile': profile})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Profile  # make sure your Profile model is imported

@login_required
def edit_profile(request):
    user = request.user

    # Ensure profile exists
    profile, created = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        profile_picture = request.FILES.get('profile_picture')

        user.username = username
        user.email = email
        if password and password == password_confirm:
            user.set_password(password)
        user.save()

        if profile_picture:
            profile.profile_picture = profile_picture
        profile.save()

        return redirect('my_account')

    return render(request, 'edit_profile.html', {'user': user, 'profile': profile})



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Order, Wishlist, Cart, Feedback
from .models import Payment

@login_required
def orders_view(request):
    """
    Show all orders placed by the logged-in user and allow sending feedback to sellers.
    """
    user = request.user
    orders = Order.objects.filter(user=user).select_related('product').order_by('-created_at')

    wishlist_count = Wishlist.objects.filter(user=user).count()
    cart_count = Cart.objects.filter(user=user).count()

    # Handle feedback submission
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        feedback_text = request.POST.get('feedback')

        if product_id and feedback_text:
            try:
                order = Order.objects.get(product_id=product_id, user=user)
                seller = order.product.user  # assuming Product has a 'user' or 'seller' FK
                Feedback.objects.create(
                    user=user,
                    seller=seller,
                    product=order.product,
                    message=feedback_text
                )
                messages.success(request, f"Your feedback was sent to {seller.username} successfully!")
            except Order.DoesNotExist:
                messages.error(request, "Invalid order or product.")
            return redirect('orders_view')

    context = {
        'user': user,
        'orders': orders,
        'wishlist_count': wishlist_count,
        'cart_count': cart_count,
    }
    return render(request, 'orders.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Order

@login_required
def buy_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')

        # Collect payment details
        payment_details = {}
        if payment_method == 'gpay':
            payment_details['upi_id'] = request.POST.get('upi_id')
        elif payment_method == 'card':
            payment_details['card_number'] = request.POST.get('card_number')
            payment_details['expiry'] = request.POST.get('expiry')
        elif payment_method == 'bank':
            payment_details['account_number'] = request.POST.get('account_number')
            payment_details['ifsc'] = request.POST.get('ifsc')

        # Create order
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=1,
            status="Pending",
        )

        # Save address & payment data (optional separate model)
        Payment.objects.create(
            user=request.user,
            order=order,
            payment_method=payment_method,
            details=payment_details,
            address=address
        )

        messages.success(request, "Your order has been placed successfully!")
        return redirect('my_orders')

    return render(request, 'buy_product.html', {'product': product})



@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_success.html', {'order': order})


@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_price = sum(item.product.current_rate for item in cart_items)

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, 'checkout.html', context)

@login_required
def buy_all(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('checkout')

    for item in cart_items:
        Order.objects.create(
            user=request.user,
            product=item.product,
            total_price=item.product.current_rate,
            quantity=1,  # If you have quantity
            status='Pending'
        )

    # Clear cart after order creation
    cart_items.delete()

    messages.success(request, "All products purchased successfully!")
    return redirect('cart')

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Feedback, Order
from .forms import FeedbackForm

@login_required
def add_feedback(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    product = order.product
    seller = product.user

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.seller = seller
            feedback.product = product
            feedback.order = order
            feedback.save()
            messages.success(request, "Feedback submitted successfully!")
            return redirect('orders_view')
    else:
        form = FeedbackForm()

    return render(request, 'feedback.html', {'form': form, 'order': order, 'product': product})


from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import get_user_model

User = get_user_model()

# Only allow superuser (admin) to access this page
@user_passes_test(lambda u: u.is_superuser)
def admin_users_list(request):
    users = User.objects.all().order_by('username')
    context = {
        'users': users
    }
    return render(request, 'admin_users_list.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Product

def admin_view_products(request):
    # Check if the user is logged in and is admin
    if not request.user.is_authenticated or request.session.get('ut') != 'admin':
        messages.error(request, "You are not authorized to view this page.")
        return redirect('login')  # replace 'login' with your login page name

    # Fetch all products from all users
    products = Product.objects.select_related('user').all()

    return render(request, 'admin_view_products.html', {'products': products})



from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Order

def admin_view_orders(request):
    # Allow only admin
    if not request.user.is_authenticated or request.session.get('ut') != 'admin':
        messages.error(request, "You are not authorized to view this page.")
        return redirect('login')  # Replace with your login page name

    orders = Order.objects.select_related('user', 'product').all().order_by('-created_at')

    return render(request, 'admin_view_orders.html', {'orders': orders})


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Advertisement
from .forms import AdvertisementForm

def admin_add_advertisement(request):
    # Check if user is admin
    if not request.user.is_authenticated or request.session.get('ut') != 'admin':
        messages.error(request, "You are not authorized to access this page.")
        return redirect('login')

    if request.method == 'POST':
        form = AdvertisementForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Advertisement added successfully!")
            return redirect('admin_add_advertisement')
    else:
        form = AdvertisementForm()

    ads = Advertisement.objects.all().order_by('-created_at')  # list of all ads
    return render(request, 'admin_add_advertisement.html', {'form': form, 'ads': ads})




from django.shortcuts import render
from django.db.models import Sum
from .models import Order
from datetime import datetime
import calendar

def monthwise_report(request):
    now = datetime.now()

    # Get month/year from GET params
    selected_month = request.GET.get('month')
    selected_year = request.GET.get('year')

    # Convert to int safely
    try:
        selected_month = int(selected_month)
    except (TypeError, ValueError):
        selected_month = None

    try:
        selected_year = int(selected_year)
    except (TypeError, ValueError):
        selected_year = None

    # Default to latest month with orders
    if not selected_month or not selected_year:
        latest_order = Order.objects.order_by('-created_at').first()
        if latest_order:
            selected_month = latest_order.created_at.month
            selected_year = latest_order.created_at.year
        else:
            selected_month = now.month
            selected_year = now.year

    # Filter orders
    orders = Order.objects.filter(
        created_at__year=selected_year,
        created_at__month=selected_month
    ).select_related('user', 'product', 'product__user')

    total_orders = orders.count()
    total_income = orders.aggregate(total=Sum('total_price'))['total'] or 0

    # Month dropdown: short month names
    month_list = list(calendar.month_abbr)[1:]  # ['Jan','Feb',..,'Dec']
    report_month_name = calendar.month_abbr[selected_month]

    year_list = list(range(2020, now.year + 1))

    context = {
        'orders': orders,
        'total_orders': total_orders,
        'total_income': total_income,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'month_list': month_list,
        'year_list': year_list,
        'report_month_name': report_month_name,
    }
    return render(request, 'monthwise_report.html', context)




# Seller view: see orders for their products
@login_required
def my_sales(request):
    orders = Order.objects.filter(product__user=request.user).order_by('-created_at')
    return render(request, 'my_sales.html', {'orders': orders})



@login_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id, product__user=request.user)

    action = request.GET.get('action')  # 'next' or 'approve' or 'reject'

    # Status flow
    status_flow = ['Pending', 'Processing', 'Approved', 'Transmit', 'Delivered']

    if order.status == 'Pending' and action == 'next':
        order.status = 'Processing'
    elif order.status == 'Processing':
        if action == 'approve':
            order.status = 'Approved'
        elif action == 'reject':
            order.status = 'Rejected'
        else:
            messages.error(request, "Invalid action.")
            return redirect('my_sales')
    elif order.status in ['Approved', 'Transmit']:
        if action == 'next':
            current_index = status_flow.index(order.status)
            order.status = status_flow[current_index + 1]
    else:
        messages.error(request, "Cannot advance this order.")
        return redirect('my_sales')

    order.save()
    messages.success(request, f"Order status updated to {order.status}")
    return redirect('my_sales')




from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.apps import apps
import re

# Import models directly if in same app:
from .models import Cart, Order, Payment  # adjust import if models in other app
# If Cart is in another app, use apps.get_model('cartapp','Cart')

def _mask_card_number(card_number: str):
    digits = re.sub(r'\D', '', (card_number or ''))
    last4 = digits[-4:] if len(digits) >= 4 else None
    masked = f"**** **** **** {last4}" if last4 else None
    return masked, last4

@login_required
def cart_payment_page(request):
    """
    Show cart summary and payment options before placing orders from cart.
    """
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('checkout')  # or other route

    # compute total
    total_price = sum(getattr(item.product, 'current_rate', 0) * getattr(item, 'quantity', 1) for item in cart_items)

    return render(request, 'cart_payment_page.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })


@login_required
def confirm_cart_payment(request):
    """
    Handle POST from cart_payment_page. Creates Order per cart item and Payment records.
    """
    if request.method != 'POST':
        return redirect('cart_payment_page')

    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('checkout')

    # get common fields
    address = (request.POST.get('address') or '').strip()
    payment_method = (request.POST.get('payment_method') or '').strip()  # values: 'COD','UPI','Card','Bank'

    if not address:
        messages.error(request, "Delivery address is required.")
        return redirect('cart_payment_page')

    # per-method fields
    upi_id = (request.POST.get('upi_id') or '').strip()
    card_holder = (request.POST.get('card_holder') or '').strip()
    card_number = (request.POST.get('card_number') or '').strip()
    card_expiry = (request.POST.get('card_expiry') or '').strip()
    # cvv = request.POST.get('card_cvv')  # do NOT store CVV
    account_number = (request.POST.get('account_number') or '').strip()
    ifsc = (request.POST.get('ifsc') or '').strip()

    # minimal validation
    if payment_method not in ('COD', 'UPI', 'Card', 'Bank'):
        messages.error(request, "Please select a valid payment method.")
        return redirect('cart_payment_page')

    if payment_method == 'UPI' and not upi_id:
        messages.error(request, "Please enter UPI ID.")
        return redirect('cart_payment_page')

    if payment_method == 'Card':
        if not (card_holder and card_number and card_expiry):
            messages.error(request, "Please fill all required card details.")
            return redirect('cart_payment_page')
        digits = re.sub(r'\D', '', card_number)
        if len(digits) < 12:
            messages.error(request, "Card number looks invalid.")
            return redirect('cart_payment_page')

    if payment_method == 'Bank' and not (account_number and ifsc):
        messages.error(request, "Please enter bank account number and IFSC.")
        return redirect('cart_payment_page')

    placed = 0
    errors = []

    # Map Order.payment_method field to your choices: Order expects 'COD' or 'Online'
    order_payment_value = 'COD' if payment_method == 'COD' else 'Online'

    try:
        with transaction.atomic():
            for item in cart_items:
                try:
                    qty = getattr(item, 'quantity', 1) or 1

                    # Create Order
                    order = Order.objects.create(
                        user=request.user,
                        product=item.product,
                        quantity=qty,
                        address=address,
                        payment_method=order_payment_value,
                        status='Pending',
                    )

                    # Prepare Payment.details dict
                    details = {}
                    pm_label = payment_method  # will be 'COD','UPI','Card','Bank'

                    if payment_method == 'COD':
                        details['note'] = 'Cash on Delivery'

                    elif payment_method == 'UPI':
                        details['upi_id'] = upi_id

                    elif payment_method == 'Card':
                        masked, last4 = _mask_card_number(card_number)
                        details['card_holder'] = card_holder
                        details['card_last4'] = last4
                        details['card_masked'] = masked
                        details['card_expiry'] = card_expiry

                    elif payment_method == 'Bank':
                        details['account_last4'] = account_number[-4:] if len(account_number) >= 4 else account_number
                        details['ifsc'] = ifsc

                    # Create Payment record linked to this order
                    Payment.objects.create(
                        user=request.user,
                        order=order,
                        payment_method=pm_label,
                        details=details,
                        address=address
                    )

                    placed += 1

                except Exception as ex_item:
                    # continue with other cart items
                    errors.append(f"Item {getattr(item, 'id', 'unknown')}: {str(ex_item)}")
                    # optionally log
                    print("Order creation failed for item:", ex_item)
                    continue

            if placed == 0:
                # force rollback
                raise Exception("No orders created.")

            # clear cart if orders placed
            cart_items.delete()

    except Exception as e:
        # top-level failure or rollback
        messages.error(request, "Could not place orders. " + ("; ".join(errors) if errors else str(e)))
        return redirect('cart_payment_page')

    messages.success(request, f"Placed {placed} order(s) successfully!")
    return redirect('cart')  # change to your order history view name


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Feedback

@login_required
def my_feedbacks(request):
    """
    Seller sees all feedback for their products.
    Feedback is marked as viewed once accessed.
    """
    feedbacks = Feedback.objects.filter(seller=request.user).order_by('-created_at')

    # Mark all unviewed feedbacks as viewed
    

    return render(request, 'my_feedbacks.html', {'feedbacks': feedbacks})


@user_passes_test(lambda u: u.is_authenticated and u.is_superuser)
def admin_feedback_list(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    return render(request, 'admin_feedback_list.html', {'feedbacks': feedbacks})



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Product, Message

@login_required
def chat_with_seller(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    seller = product.user
    buyer = request.user

    # Fetch messages between buyer and seller for this product
    messages = Message.objects.filter(
        product=product
    ).filter(
        Q(sender=buyer, receiver=seller) | Q(sender=seller, receiver=buyer)
    ).order_by('timestamp')

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(sender=buyer, receiver=seller, product=product, content=content)
            return redirect('chat_with_seller', product_id=product.id)

    return render(request, 'chat.html', {'messages': messages, 'product': product, 'seller': seller})

@login_required
def my_chats(request):
    user = request.user
    messages = Message.objects.filter(Q(sender=user) | Q(receiver=user)).order_by('-timestamp')

    # Group messages by product + other user
    chats_dict = {}
    for msg in messages:
        other_user = msg.receiver if msg.sender == user else msg.sender
        key = (msg.product.id, other_user.id)
        if key not in chats_dict:
            chats_dict[key] = {
                'product': msg.product,
                'user': other_user,
                'last_message': msg
            }

    class ChatObj:
        def __init__(self, product, user, last_message):
            self.product = product
            self.user = user
            self.last_message = last_message

    chats = [ChatObj(v['product'], v['user'], v['last_message']) for v in chats_dict.values()]
    return render(request, 'my_chats.html', {'chats': chats})

from django.conf import settings
User = get_user_model()  
@login_required
def chat_view(request, product_id, other_user_id):
    product = get_object_or_404(Product, id=product_id)
    other_user = get_object_or_404(User, id=other_user_id)  # <-- must be a model class
    me = request.user
    messages_qs = Message.objects.filter(
        product=product
    ).filter(
        Q(sender=me, receiver=other_user) | Q(sender=other_user, receiver=me)
    ).order_by('timestamp')

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(sender=me, receiver=other_user, product=product, content=content)
            return redirect('chat_view', product_id=product.id, other_user_id=other_user.id)

    return render(request, 'chat.html', {
        'messages': messages_qs,
        'product': product,
        'other_user': other_user
    })

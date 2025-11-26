from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse
from django.conf import settings
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from .forms import RegisterForm, ProfileForm
from django.db.models import Q
import stripe, json
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
stripe.api_key = settings.STRIPE_SECRET_KEY
from .forms import ContactForm
def home(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    query = request.GET.get('q')
    category_id = request.GET.get('category')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id:
        products = products.filter(category_id=category_id)
    return render(request, 'shop/home.html', {'products': products, 'categories': categories, 'search_query': query, 'selected_category': category_id})

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'shop/product_detail.html', {'product': product})

@login_required
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)
    cart, created = Cart.objects.get_or_create(user=request.user, ordered=False)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user, ordered=False)
    if request.method == 'POST':
        for item in cart.items.all():
            qty = request.POST.get(f'quantity_{item.id}')
            if qty:
                item.quantity = int(qty)
                item.save()
    return render(request, 'shop/cart.html', {'cart': cart})

@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user, ordered=False)
    total_amount = int(cart.total() * 100)
    if request.method == 'POST':
        intent = stripe.PaymentIntent.create(
            amount=total_amount,
            currency='usd',
            metadata={'user_id': request.user.id}
        )
        order = Order.objects.create(user=request.user, total_amount=cart.total(), stripe_payment_intent=intent.id)
        for item in cart.items.all():
            OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity, price=item.product.price)
        return render(request, 'shop/payment.html', {'client_secret': intent.client_secret, 'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY})
    return render(request, 'shop/checkout.html', {'cart': cart})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user, completed=True)
    return render(request, 'shop/order_history.html', {'orders': orders})

@csrf_exempt
@login_required
def mark_order_completed(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        payment_intent_id = data.get('payment_intent')
        order = Order.objects.get(stripe_payment_intent=payment_intent_id)
        order.completed = True
        order.save()
        return JsonResponse({'status': 'success'})

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'shop/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'shop/profile.html', {'form': form})


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            user_email = form.cleaned_data["email"]
            message = form.cleaned_data["message"]

            full_message = f"From: {name}\nEmail: {user_email}\n\nMessage:\n{message}"

            send_mail(
                subject=f"Contact from {name}",
                message=full_message,
                from_email=settings.DEFAULT_FROM_EMAIL,         # Gmail အကောင့်
                recipient_list=[settings.EMAIL_HOST_USER],       # Gmail အကောင့်ကိုပို့မယ်
                fail_silently=False,
            )

            return render(request, "shop/contact.html", {"form": ContactForm(), "success": True})
    else:
        form = ContactForm()

    return render(request, "shop/contact.html", {"form": form})

def products(request):

    categories = Category.objects.all()
    product_list = Product.objects.all()

    # GET parameters
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'newest')

    # SEARCH
    if search_query:
        product_list = product_list.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # CATEGORY FILTER
    if category_id and category_id != "None":
        product_list = product_list.filter(category_id=category_id)

    # SORTING
    if sort_by == "low":
        product_list = product_list.order_by('price')
    elif sort_by == "high":
        product_list = product_list.order_by('-price')
    elif sort_by == "oldest":
        product_list = product_list.order_by('id')
    else:  # newest
        product_list = product_list.order_by('-id')

    # PAGINATION
    paginator = Paginator(product_list, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "shop/products.html", {
        "categories": categories,
        "products": page_obj.object_list,
        "page_obj": page_obj,
        "selected_category": category_id,
        "search_query": search_query,
        "sort_by": sort_by,
    })

def remove_from_cart(request, item_id):
    from .models import CartItem

    item = CartItem.objects.get(id=item_id)
    item.delete()

    return redirect('view_cart')

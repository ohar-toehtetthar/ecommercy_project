from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<int:id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-history/', views.order_history, name='order_history'),
    path('mark-order-completed/', views.mark_order_completed, name='mark_order_completed'),

    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='shop/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path("contact/", views.contact, name="contact"),
    path('products/', views.products, name='products'),

    path('profile/', views.profile, name='profile'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

]


from django.urls import path
from . import views

urlpatterns = [
    path ('',views.index),
    path ('about',views.about),
    path ('services',views.services),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('do_logout/', views.logout_view, name='logout'),
    path('products/', views.my_products, name='my_products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('all_products/', views.all_products, name='all_products'),
    path('order/<int:product_id>/', views.order_product, name='order_product'),
    path('orders/', views.my_orders, name='my_orders'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('edit/<int:category_id>/', views.edit_category, name='edit_category'),
    path('delete/<int:category_id>/', views.delete_category, name='delete_category'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('add_to_wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
   # urls.py
path('wishlist/remove/<int:pk>/', views.remove_from_wishlist, name='remove_from_wishlist'),

    path('wishlist/buy/<int:product_id>/', views.buy_now_from_wishlist, name='buy_now_from_wishlist'),
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/update/<int:pk>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('my_account/', views.my_account, name='my_account'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
     path('orders/', views.orders_view, name='orders_view'),
     path('buy/<int:product_id>/', views.buy_product, name='buy_product'),
    path('order_success/<int:order_id>/', views.order_success, name='order_success'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:order_id>/feedback/', views.add_feedback, name='add_feedback'),
    path('users/', views.admin_users_list, name='admin_users_list'),
   path('view-products/', views.admin_view_products, name='admin_view_products'),
    path('view-orders/', views.admin_view_orders, name='admin_view_orders'),
   path('advertisements/', views.admin_add_advertisement, name='admin_add_advertisement'),
    path('monthwise-report/', views.monthwise_report, name='monthwise_report'),
path('my-sales/', views.my_sales, name='my_sales'),
    path('update-order/<int:order_id>/', views.update_order_status, name='update_order_status'),
   path('buy-all/', views.buy_all, name='buy_all'),
   path('payment/', views.cart_payment_page, name='cart_payment_page'),
    path('confirm-cart-payment/', views.confirm_cart_payment, name='confirm_cart_payment'),
    path("admin-feedbacks/", views.admin_feedback_list, name="admin_feedback_list"),
   path('my-feedbacks/', views.my_feedbacks, name='my_feedbacks'),
    path('chat/<int:product_id>/', views.chat_with_seller, name='chat_with_seller'),
    path('my-chats/', views.my_chats, name='my_chats'),

    # Chat with specific user for a product
    path('chat/<int:product_id>/<int:other_user_id>/', views.chat_view, name='chat_view'),


]
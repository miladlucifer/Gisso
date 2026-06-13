from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart_detail, name='cart-detail'),
    path('cart/add/', views.add_to_cart, name='cart-add'),
    path('cart/item/<int:item_id>/', views.update_cart_item, name='cart-item-update'),
    path('cart/item/<int:item_id>/remove/', views.remove_cart_item, name='cart-item-remove'),
    path('cart/clear/', views.clear_cart, name='cart-clear'),
    path('addresses/', views.AddressListCreateView.as_view(), name='address-list'),
    path('addresses/<int:pk>/', views.AddressDetailView.as_view(), name='address-detail'),
    path('orders/create-from-cart/', views.create_order_from_cart, name='order-create-from-cart'),
    path('orders/', views.OrderListView.as_view(), name='order-list'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
]

from django.contrib import admin
from .models import Address, Cart, CartItem, Order, OrderItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['unit_price', 'total_price']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'token', 'subtotal', 'total_price', 'updated_at']
    search_fields = ['user__username', 'token']
    inlines = [CartItemInline]


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone', 'city', 'postal_code', 'user', 'created_at']
    search_fields = ['full_name', 'phone', 'city', 'postal_code', 'address_line']
    list_filter = ['city']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_title', 'variant_title', 'unit_price', 'total_price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'subtotal', 'shipping_cost', 'total_price', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['id', 'user__username', 'address__full_name', 'address__phone']
    readonly_fields = ['subtotal', 'discount', 'shipping_cost', 'total_price', 'created_at', 'updated_at']
    inlines = [OrderItemInline]

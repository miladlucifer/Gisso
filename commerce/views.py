from django.db import transaction
from django.db.models import Prefetch
from rest_framework import generics, permissions, serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from products.models import ProductImage
from .models import Address, Cart, CartItem, Order
from .serializers import (
    AddCartItemSerializer,
    AddressSerializer,
    CartSerializer,
    CreateOrderFromCartSerializer,
    OrderSerializer,
    UpdateCartItemSerializer,
)

CART_TOKEN_COOKIE = 'cart_token'


def get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart

    token = request.COOKIES.get(CART_TOKEN_COOKIE) or request.headers.get('X-Cart-Token')

    if token:
        try:
            return Cart.objects.get(token=token, user__isnull=True)
        except (Cart.DoesNotExist, ValueError):
            pass

    return Cart.objects.create()


def cart_response(request, cart, status_code=status.HTTP_200_OK):
    serializer = CartSerializer(cart)
    response = Response(serializer.data, status=status_code)

    if not request.user.is_authenticated:
        response.set_cookie(
            CART_TOKEN_COOKIE,
            str(cart.token),
            max_age=60 * 60 * 24 * 30,
            samesite='Lax'
        )

    return response


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def cart_detail(request):
    base_cart = get_cart(request)

    cart = (
        Cart.objects
        .prefetch_related(
            Prefetch(
                'items',
                queryset=CartItem.objects
                .select_related('product', 'variant')
                .prefetch_related(
                    Prefetch(
                        'product__images',
                        queryset=ProductImage.objects.order_by('-is_main')
                    )
                )
            )
        )
        .get(id=base_cart.id)
    )

    cart.update_totals()

    return cart_response(request, cart)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def add_to_cart(request):
    cart = get_cart(request)

    serializer = AddCartItemSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    product = serializer.validated_data['product']
    variant = serializer.validated_data['variant']
    quantity = serializer.validated_data['quantity']

    unit_price = variant.final_price if variant else product.final_price
    available_stock = variant.stock if variant else product.total_stock

    with transaction.atomic():
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={
                'quantity': quantity,
                'unit_price': unit_price,
            }
        )

        if not created:
            new_quantity = item.quantity + quantity

            if product.track_inventory and not product.allow_backorder and new_quantity > available_stock:
                raise serializers.ValidationError('موجودی محصول کافی نیست.')

            item.quantity = new_quantity
            item.unit_price = unit_price
            item.save(update_fields=['quantity', 'unit_price', 'total_price', 'updated_at'])

        cart.update_totals()

    return cart_response(request, cart)


@api_view(['PATCH'])
@permission_classes([permissions.AllowAny])
def update_cart_item(request, item_id):
    cart = get_cart(request)

    serializer = UpdateCartItemSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        item = cart.items.select_related('product', 'variant').get(id=item_id)
    except CartItem.DoesNotExist:
        return Response({'detail': 'آیتم یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)

    quantity = serializer.validated_data['quantity']

    available_stock = item.variant.stock if item.variant else item.product.total_stock

    if item.product.track_inventory and not item.product.allow_backorder and quantity > available_stock:
        raise serializers.ValidationError('موجودی محصول کافی نیست.')

    with transaction.atomic():
        item.unit_price = item.variant.final_price if item.variant else item.product.final_price
        item.quantity = quantity
        item.save(update_fields=['unit_price', 'quantity', 'total_price', 'updated_at'])

        cart.update_totals()

    return cart_response(request, cart)


@api_view(['DELETE'])
@permission_classes([permissions.AllowAny])
def remove_cart_item(request, item_id):
    cart = get_cart(request)

    try:
        item = cart.items.get(id=item_id)
    except CartItem.DoesNotExist:
        return Response({'detail': 'آیتم یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)

    with transaction.atomic():
        item.delete()
        cart.update_totals()

    return cart_response(request, cart)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def clear_cart(request):
    cart = get_cart(request)

    with transaction.atomic():
        cart.items.all().delete()
        cart.update_totals()

    return cart_response(request, cart)


class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Address.objects.filter(user=self.request.user)

        cart = get_cart(self.request)
        return Address.objects.filter(cart_token=cart.token)

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save(cart_token=get_cart(self.request).token)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Address.objects.filter(user=self.request.user)

        cart = get_cart(self.request)
        return Address.objects.filter(cart_token=cart.token)


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = (
            Order.objects
            .prefetch_related('items')
            .select_related('address')
            .order_by('-created_at')
        )

        if self.request.user.is_authenticated:
            return queryset.filter(user=self.request.user)

        cart = get_cart(self.request)
        return queryset.filter(cart_token=cart.token)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = (
            Order.objects
            .prefetch_related('items')
            .select_related('address')
        )

        if self.request.user.is_authenticated:
            return queryset.filter(user=self.request.user)

        cart = get_cart(self.request)
        return queryset.filter(cart_token=cart.token)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def create_order_from_cart(request):
    cart = get_cart(request)

    serializer = CreateOrderFromCartSerializer(
        data=request.data,
        context={
            'request': request,
            'cart': cart
        }
    )

    serializer.is_valid(raise_exception=True)

    order = serializer.save()

    return Response(
        OrderSerializer(order).data,
        status=status.HTTP_201_CREATED
    )

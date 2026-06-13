from django.db import transaction
from rest_framework import serializers

from products.models import Product, ProductVariant
from products.serializers import ProductImageSerializer
from .models import Address, Cart, CartItem, Order, OrderItem


class CartProductSerializer(serializers.ModelSerializer):
    main_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'title', 'slug', 'status', 'main_image', 'is_in_stock']

    def get_main_image(self, obj):
        image = obj.images.filter(is_main=True).first() or obj.images.first()
        return ProductImageSerializer(image).data if image else None


class CartVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ['id', 'title', 'sku', 'stock', 'attributes', 'is_in_stock']


class CartItemSerializer(serializers.ModelSerializer):
    product = CartProductSerializer(read_only=True)
    variant = CartVariantSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'variant', 'quantity', 'unit_price', 'total_price', 'created_at', 'updated_at']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'token', 'items', 'subtotal', 'total_price', 'total_items', 'created_at', 'updated_at']


class AddCartItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(min_value=1, default=1)

    def validate(self, attrs):
        try:
            product = Product.objects.get(id=attrs['product_id'], is_active=True)
        except Product.DoesNotExist as exc:
            raise serializers.ValidationError('محصول یافت نشد.') from exc

        variant = None
        if attrs.get('variant_id'):
            try:
                variant = ProductVariant.objects.select_related('product').get(
                    id=attrs['variant_id'],
                    product=product,
                    is_active=True,
                )
            except ProductVariant.DoesNotExist as exc:
                raise serializers.ValidationError('تنوع محصول یافت نشد.') from exc

        requested_quantity = attrs['quantity']
        available_stock = variant.stock if variant else product.total_stock
        is_available = variant.is_in_stock if variant else product.is_in_stock
        if product.status != 'available' or not is_available or (product.track_inventory and not product.allow_backorder and requested_quantity > available_stock):
            raise serializers.ValidationError('موجودی محصول کافی نیست.')

        attrs['product'] = product
        attrs['variant'] = variant
        return attrs


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'full_name', 'phone', 'city', 'postal_code', 'address_line', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderItemSerializer(serializers.ModelSerializer):
    product_slug = serializers.CharField(source='product.slug', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_slug', 'variant', 'product_title', 'variant_title', 'quantity', 'unit_price', 'total_price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    address = AddressSerializer(read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'status', 'subtotal', 'discount', 'shipping_cost', 'total_price', 'address', 'items', 'created_at', 'updated_at']


class CreateOrderFromCartSerializer(serializers.Serializer):
    address_id = serializers.IntegerField(required=False, allow_null=True)
    address = AddressSerializer(required=False)
    shipping_cost = serializers.DecimalField(max_digits=12, decimal_places=0, required=False, default=0)

    def validate(self, attrs):
        if not attrs.get('address_id') and not attrs.get('address'):
            raise serializers.ValidationError('انتخاب یا ثبت آدرس الزامی است.')
        return attrs

    def save(self, **kwargs):
        cart = self.context['cart']
        request = self.context['request']

        with transaction.atomic():
            cart_items = list(
                cart.items.select_for_update().select_related('product', 'variant')
            )

            if not cart_items:
                raise serializers.ValidationError('سبد خرید خالی است.')

            address = self._get_or_create_address(request, cart)

            subtotal = sum(item.total_price for item in cart_items)
            shipping_cost = self.validated_data.get('shipping_cost') or 0

            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                cart_token=cart.token,
                address=address,
                subtotal=subtotal,
                discount=0,
                shipping_cost=shipping_cost,
                total_price=subtotal + shipping_cost,
            )

            for item in cart_items:
                self._reserve_inventory(item)

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    variant=item.variant,
                    product_title=item.product.title,
                    variant_title=item.variant.title if item.variant else '',
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total_price=item.total_price,
                )

            cart.items.all().delete()
            cart.update_totals()

            return order

    def _get_or_create_address(self, request, cart):
        if self.validated_data.get('address_id'):
            queryset = Address.objects.all()

            if request.user.is_authenticated:
                queryset = queryset.filter(user=request.user)
            else:
                queryset = queryset.filter(cart_token=cart.token)

            try:
                return queryset.get(id=self.validated_data['address_id'])
            except Address.DoesNotExist as exc:
                raise serializers.ValidationError('آدرس انتخاب‌شده معتبر نیست.') from exc

        address_serializer = AddressSerializer(data=self.validated_data['address'])
        address_serializer.is_valid(raise_exception=True)

        return Address.objects.create(
            user=request.user if request.user.is_authenticated else None,
            cart_token=None if request.user.is_authenticated else cart.token,
            **address_serializer.validated_data,
        )

    def _reserve_inventory(self, item):
        product = item.product
        variant = item.variant

        if variant:
            if product.track_inventory and not product.allow_backorder and variant.stock < item.quantity:
                raise serializers.ValidationError(f'موجودی {product.title} کافی نیست.')

            if product.track_inventory and not product.allow_backorder:
                variant.stock -= item.quantity
                variant.save(update_fields=['stock', 'updated_at'])
            return

        if product.track_inventory and not product.allow_backorder and product.stock < item.quantity:
            raise serializers.ValidationError(f'موجودی {product.title} کافی نیست.')

        if product.track_inventory and not product.allow_backorder:
            product.stock -= item.quantity
            product.save(update_fields=['stock', 'updated_at'])


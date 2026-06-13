from rest_framework import serializers
from .models import (
    Brand,
    Category,
    Color,
    Product,
    ProductAttribute,
    ProductAttributeValue,
    ProductDiscount,
    ProductImage,
    ProductTag,
    ProductVariant,
    Size,
)


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'image', 'children', 'is_active']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        if children.exists():
            return CategorySerializer(children, many=True, context=self.context).data
        return []


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'logo', 'description']


class ProductTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductTag
        fields = ['id', 'name', 'slug']


class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'slug', 'hex_code']


class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'name', 'slug', 'order']


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_main', 'order']

    def get_image(self, obj):
        request = self.context.get('request')
        if not obj.image:
            return None
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url


class ProductAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = ['id', 'name', 'slug', 'is_filterable']


class ProductAttributeValueSerializer(serializers.ModelSerializer):
    attribute = ProductAttributeSerializer(read_only=True)

    class Meta:
        model = ProductAttributeValue
        fields = ['id', 'attribute', 'value']


class ProductVariantSerializer(serializers.ModelSerializer):
    image = ProductImageSerializer(read_only=True)
    color = ColorSerializer(read_only=True)
    size = SizeSerializer(read_only=True)
    final_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            'id', 'title', 'sku', 'price', 'discount_price', 'final_price',
            'stock', 'color', 'size', 'attributes', 'image', 'is_active', 'is_in_stock',
        ]


class ProductDiscountSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductDiscount
        fields = [
            'id', 'title', 'discount_type', 'value', 'starts_at', 'ends_at',
            'priority', 'is_active',
        ]


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    main_image = serializers.SerializerMethodField()
    tags = ProductTagSerializer(many=True, read_only=True)
    total_stock = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'title', 'slug', 'category_name', 'brand_name',
            'price', 'discount_price', 'final_price', 'discount_percent',
            'status', 'short_description', 'main_image', 'is_featured',
            'tags', 'total_stock', 'is_in_stock', 'is_low_stock', 'created_at',
        ]

    def get_main_image(self, obj):
        main_image = obj.images.filter(is_main=True).first() or obj.images.first()
        if main_image:
            return ProductImageSerializer(main_image, context=self.context).data
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    main_image = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True, read_only=True)
    variants = serializers.SerializerMethodField()
    attributes = ProductAttributeValueSerializer(source='attribute_values', many=True, read_only=True)
    tags = ProductTagSerializer(many=True, read_only=True)
    active_discount = serializers.SerializerMethodField()
    related_products = serializers.SerializerMethodField()
    total_stock = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'title', 'slug', 'category', 'brand', 'brand_name',
            'category_name', 'tags', 'price', 'discount_price', 'final_price',
            'discount_percent', 'stock', 'total_stock', 'low_stock_threshold',
            'track_inventory', 'allow_backorder', 'is_in_stock', 'is_low_stock',
            'status', 'description', 'short_description', 'how_to_use',
            'ingredients', 'weight', 'dimensions', 'meta_title',
            'meta_description', 'main_image', 'images', 'variants',
            'attributes', 'active_discount', 'related_products', 'is_active',
            'is_featured', 'created_at', 'updated_at',
        ]

    def get_main_image(self, obj):
        main_image = obj.images.filter(is_main=True).first() or obj.images.first()
        if main_image:
            return ProductImageSerializer(main_image, context=self.context).data
        return None

    def get_variants(self, obj):
        variants = obj.variants.filter(is_active=True).select_related('color', 'size', 'image')
        return ProductVariantSerializer(variants, many=True, context=self.context).data

    def get_active_discount(self, obj):
        discount = obj.active_discount
        if discount:
            return ProductDiscountSerializer(discount).data
        return None

    def get_related_products(self, obj):
        related_products = Product.objects.filter(
            is_active=True,
            category=obj.category,
        ).exclude(id=obj.id).select_related(
            'category', 'brand'
        ).prefetch_related('images', 'tags')[:4]
        return ProductListSerializer(related_products, many=True).data

from django.db.models import F, Max, Min, Q
from django.db.models.functions import Coalesce
from django_filters import rest_framework as django_filters
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Brand, Category, Product, ProductAttribute, ProductAttributeValue
from .serializers import (
    BrandSerializer,
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
)


def get_category_descendant_ids(category):
    ids = [category.id]
    for child in category.children.filter(is_active=True):
        ids.extend(get_category_descendant_ids(child))
    return ids


class ProductFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(method='filter_category')
    category__slug = django_filters.CharFilter(method='filter_category')
    brand = django_filters.CharFilter(field_name='brand__slug')
    brand__slug = django_filters.CharFilter(field_name='brand__slug')
    min_price = django_filters.NumberFilter(field_name='effective_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='effective_price', lookup_expr='lte')
    tag = django_filters.CharFilter(field_name='tags__slug')
    attributes = django_filters.CharFilter(method='filter_attributes')

    class Meta:
        model = Product
        fields = ['status', 'is_featured']

    def filter_category(self, queryset, name, value):
        try:
            category = Category.objects.get(slug=value, is_active=True)
        except Category.DoesNotExist:
            return queryset.none()
        return queryset.filter(category_id__in=get_category_descendant_ids(category))

    def filter_attributes(self, queryset, name, value):
        for pair in [item.strip() for item in value.split(',') if item.strip()]:
            if ':' not in pair:
                continue
            slug, attribute_value = [part.strip() for part in pair.split(':', 1)]
            queryset = queryset.filter(
                attribute_values__attribute__slug=slug,
                attribute_values__value=attribute_value,
            )
        return queryset

    @property
    def qs(self):
        queryset = super().qs
        for key, value in self.data.items():
            if key.startswith('attr_') and value:
                queryset = queryset.filter(
                    attribute_values__attribute__slug=key[5:],
                    attribute_values__value=value,
                )
        return queryset.distinct()


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True, parent=None)
    serializer_class = CategorySerializer
    lookup_field = 'slug'

    @action(detail=False, methods=['get'])
    def tree(self, request):
        categories = Category.objects.filter(is_active=True, parent=None).prefetch_related('children')
        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def products(self, request, slug=None):
        category = self.get_object()
        products = Product.objects.filter(
            category_id__in=get_category_descendant_ids(category),
            is_active=True,
        ).select_related('category', 'brand').prefetch_related('images', 'tags')

        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)

        serializer = ProductListSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)


class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Brand.objects.all().order_by('name')
    serializer_class = BrandSerializer
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'id']


class FinalPriceOrderingFilter(filters.OrderingFilter):
    ordering_param_map = {
        'final_price': 'effective_price',
        '-final_price': '-effective_price',
    }

    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view)
        if not ordering:
            return ordering
        return [self.ordering_param_map.get(field, field) for field in ordering]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = 'slug'
    filter_backends = [django_filters.DjangoFilterBackend, filters.SearchFilter, FinalPriceOrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['title', 'description', 'brand__name', 'category__name', 'tags__name', 'attribute_values__value']
    ordering_fields = ['price', 'final_price', 'created_at', 'title']

    def get_queryset(self):
        return Product.objects.filter(is_active=True).select_related(
            'category', 'brand'
        ).prefetch_related(
            'images', 'tags', 'variants__image', 'attribute_values__attribute', 'discounts'
        ).annotate(
            effective_price=Coalesce('discount_price', F('price'))
        ).distinct()

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer

    @action(detail=False, methods=['get'])
    def featured(self, request):
        products = self.get_queryset().filter(is_featured=True)[:10]
        serializer = ProductListSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def related(self, request, slug=None):
        product = self.get_object()
        related_products = self.get_queryset().filter(
            Q(category=product.category) | Q(brand=product.brand) | Q(tags__in=product.tags.all())
        ).exclude(id=product.id).distinct()[:8]
        serializer = ProductListSerializer(related_products, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='filter-metadata')
    def filter_metadata(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        price_range = queryset.aggregate(
            min_price=Min('effective_price'),
            max_price=Max('effective_price'),
        )
        brand_ids = queryset.exclude(brand__isnull=True).values_list('brand_id', flat=True).distinct()
        category_ids = queryset.values_list('category_id', flat=True).distinct()
        attributes = []
        filterable_attributes = ProductAttribute.objects.filter(is_filterable=True).order_by('name')
        for attribute in filterable_attributes:
            values = ProductAttributeValue.objects.filter(
                product__in=queryset,
                attribute=attribute,
            ).values_list('value', flat=True).distinct().order_by('value')
            value_list = list(values)
            if value_list:
                attributes.append({
                    'id': attribute.id,
                    'name': attribute.name,
                    'slug': attribute.slug,
                    'values': value_list,
                })

        return Response({
            'price_range': price_range,
            'brands': BrandSerializer(Brand.objects.filter(id__in=brand_ids).order_by('name'), many=True).data,
            'categories': CategorySerializer(Category.objects.filter(id__in=category_ids, is_active=True).order_by('name'), many=True).data,
            'attributes': attributes,
        })

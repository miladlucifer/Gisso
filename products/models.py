from django.db import models
from django.db.models import Q, Sum
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True,
        related_name='children', verbose_name='دسته‌بندی مادر'
    )
    image = models.ImageField(upload_to='categories/', null=True, blank=True)
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    logo = models.ImageField(upload_to='brands/', null=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'برند'
        verbose_name_plural = 'برندها'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductTag(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام برچسب')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True)

    class Meta:
        verbose_name = 'برچسب محصول'
        verbose_name_plural = 'برچسب‌های محصول'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductAttribute(models.Model):
    name = models.CharField(max_length=120, unique=True, verbose_name='نام ویژگی')
    slug = models.SlugField(max_length=140, unique=True, allow_unicode=True, blank=True)
    is_filterable = models.BooleanField(default=True, verbose_name='قابل فیلتر')

    class Meta:
        verbose_name = 'ویژگی محصول'
        verbose_name_plural = 'ویژگی‌های محصول'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    STATUS_CHOICES = (
        ('available', 'موجود'),
        ('unavailable', 'ناموجود'),
        ('coming_soon', 'به زودی'),
    )

    title = models.CharField(max_length=300, verbose_name='عنوان محصول')
    slug = models.SlugField(max_length=300, unique=True, allow_unicode=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='دسته‌بندی')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name='برند')
    tags = models.ManyToManyField(ProductTag, blank=True, related_name='products', verbose_name='برچسب‌ها')
    price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name='قیمت (تومان)')
    discount_price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name='قیمت با تخفیف')
    stock = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    low_stock_threshold = models.PositiveIntegerField(default=5, verbose_name='حد هشدار موجودی')
    track_inventory = models.BooleanField(default=True, verbose_name='مدیریت موجودی')
    allow_backorder = models.BooleanField(default=False, verbose_name='اجازه پیش‌خرید')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name='وضعیت')
    description = models.TextField(verbose_name='توضیحات')
    short_description = models.CharField(max_length=500, verbose_name='توضیحات کوتاه')
    how_to_use = models.TextField(null=True, blank=True, verbose_name='نحوه استفاده')
    ingredients = models.TextField(null=True, blank=True, verbose_name='ترکیبات')
    weight = models.CharField(max_length=50, null=True, blank=True, verbose_name='وزن')
    dimensions = models.CharField(max_length=100, null=True, blank=True, verbose_name='ابعاد')
    meta_title = models.CharField(max_length=200, null=True, blank=True, verbose_name='متا تایتل')
    meta_description = models.TextField(max_length=300, null=True, blank=True, verbose_name='متا توضیحات')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, verbose_name='محصول ویژه')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    @property
    def active_discount(self):
        now = timezone.now()
        return self.discounts.filter(
            is_active=True,
            starts_at__lte=now,
        ).filter(
            Q(ends_at__isnull=True) | Q(ends_at__gte=now)
        ).order_by('-priority', '-created_at').first()

    @property
    def final_price(self):
        active_discount = self.active_discount
        if active_discount:
            return active_discount.apply_to(self.price)
        if self.discount_price:
            return self.discount_price
        return self.price

    @property
    def discount_percent(self):
        if self.price > 0 and self.final_price < self.price:
            return int((1 - self.final_price / self.price) * 100)
        return 0

    @property
    def total_stock(self):
        variant_stock = self.variants.filter(is_active=True).aggregate(total=Sum('stock'))['total']
        return variant_stock if variant_stock is not None else self.stock

    @property
    def is_low_stock(self):
        return self.track_inventory and 0 < self.total_stock <= self.low_stock_threshold

    @property
    def is_in_stock(self):
        if not self.track_inventory or self.allow_backorder:
            return True
        return self.total_stock > 0


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/', verbose_name='تصویر')
    alt_text = models.CharField(max_length=200, verbose_name='متن جایگزین')
    is_main = models.BooleanField(default=False, verbose_name='تصویر اصلی')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'تصویر محصول'
        verbose_name_plural = 'تصاویر محصول'
        ordering = ['order']

    def __str__(self):
        return f"تصویر {self.product.title}"


class ProductAttributeValue(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='attribute_values')
    attribute = models.ForeignKey(ProductAttribute, on_delete=models.CASCADE, related_name='values')
    value = models.CharField(max_length=200, verbose_name='مقدار')

    class Meta:
        verbose_name = 'مقدار ویژگی محصول'
        verbose_name_plural = 'مقادیر ویژگی محصول'
        unique_together = ['product', 'attribute', 'value']
        ordering = ['attribute__name', 'value']

    def __str__(self):
        return f"{self.attribute.name}: {self.value}"


class Color(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام رنگ')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True)
    hex_code = models.CharField(max_length=7, verbose_name='کد رنگ')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'رنگ'
        verbose_name_plural = 'رنگ‌ها'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        if self.hex_code and not self.hex_code.startswith('#'):
            self.hex_code = f'#{self.hex_code}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Size(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام سایز')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True)
    order = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'سایز'
        verbose_name_plural = 'سایزها'
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    title = models.CharField(max_length=200, verbose_name='عنوان تنوع')
    color = models.ForeignKey(Color, on_delete=models.PROTECT, null=True, blank=True, related_name='variants', verbose_name='رنگ')
    size = models.ForeignKey(Size, on_delete=models.PROTECT, null=True, blank=True, related_name='variants', verbose_name='سایز')
    sku = models.CharField(max_length=80, unique=True, null=True, blank=True, verbose_name='SKU')
    price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name='قیمت اختصاصی')
    discount_price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name='قیمت تخفیف اختصاصی')
    stock = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    attributes = models.JSONField(default=dict, blank=True, verbose_name='ویژگی‌های تنوع')
    image = models.ForeignKey(ProductImage, on_delete=models.SET_NULL, null=True, blank=True, related_name='variants')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'تنوع محصول'
        verbose_name_plural = 'تنوع‌های محصول'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'color', 'size'],
                name='unique_product_color_size_variant',
            ),
        ]

    def __str__(self):
        return f"{self.product.title} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.title:
            parts = [str(value) for value in (self.color, self.size) if value]
            self.title = ' / '.join(parts) if parts else self.product.title
        if not self.attributes:
            attributes = {}
            if self.color:
                attributes['color'] = self.color.name
            if self.size:
                attributes['size'] = self.size.name
            self.attributes = attributes
        super().save(*args, **kwargs)

    @property
    def final_price(self):
        if self.discount_price:
            return self.discount_price
        if self.price:
            return self.price
        return self.product.final_price

    @property
    def is_in_stock(self):
        if not self.product.track_inventory or self.product.allow_backorder:
            return True
        return self.stock > 0


class ProductDiscount(models.Model):
    PERCENTAGE = 'percentage'
    FIXED_AMOUNT = 'fixed_amount'
    FIXED_PRICE = 'fixed_price'
    DISCOUNT_TYPE_CHOICES = (
        (PERCENTAGE, 'درصدی'),
        (FIXED_AMOUNT, 'مبلغ ثابت'),
        (FIXED_PRICE, 'قیمت ثابت'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='discounts')
    title = models.CharField(max_length=150, verbose_name='عنوان تخفیف')
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default=PERCENTAGE)
    value = models.DecimalField(max_digits=12, decimal_places=0, verbose_name='مقدار')
    starts_at = models.DateTimeField(default=timezone.now, verbose_name='شروع')
    ends_at = models.DateTimeField(null=True, blank=True, verbose_name='پایان')
    priority = models.PositiveIntegerField(default=0, verbose_name='اولویت')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تخفیف محصول'
        verbose_name_plural = 'تخفیف‌های محصول'
        ordering = ['-priority', '-created_at']

    def apply_to(self, price):
        if self.discount_type == self.PERCENTAGE:
            return max(0, price - (price * self.value / 100))
        if self.discount_type == self.FIXED_AMOUNT:
            return max(0, price - self.value)
        return min(price, self.value)

    def __str__(self):
        return f"{self.product.title} - {self.title}"

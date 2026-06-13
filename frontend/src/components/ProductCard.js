import { cart } from '../store/cart.js';
import { showToast } from '../utils/dom.js';

const MEDIA_BASE = import.meta.env.VITE_API_BASE;


const getImageUrl = (path) => {
  if (!path) return '/public/images/placeholder.jpg';
  if (path.startsWith('http')) return path;        // قبلاً مطلق است → دست نزن
  return `${MEDIA_BASE}${path}`;                    // نسبی بود → prefix بزن
};

export function ProductCard(product) {
  const {
    id, slug,
    title: name,                 // title → name
    category_name: category,     // category_name → category
    is_in_stock: in_stock = true,
    discount_percent,
  } = product;

  // قیمت نهایی (با تخفیف) و قیمت اصلی (خط‌خورده)
  const price = product.final_price ?? Number(product.price);
  const comparePrice = discount_percent > 0 ? Number(product.price) : null;

  // عکس اصلی + آدرس کامل
  const rawImage = product.main_image?.image;
  const thumbnail = rawImage
    ? `${MEDIA_BASE}${rawImage}`
    : '/public/images/placeholder.jpg';

  const discount = discount_percent > 0 ? discount_percent : null;

  const formattedPrice = new Intl.NumberFormat('fa-IR').format(price);
  const formattedCompare = comparePrice
    ? new Intl.NumberFormat('fa-IR').format(comparePrice)
    : null;

  const card = document.createElement('article');
  card.className = 'product-card reveal';
  card.setAttribute('aria-label', name);

  card.innerHTML = `
    <a href="/product/${slug}/" class="block">
      <div class="card-image relative overflow-hidden aspect-[3/4] bg-nude">
        <img
          src="${thumbnail}"
          alt="${name}"
          class="w-full h-full object-cover transition-transform duration-700"
          loading="lazy" decoding="async"
          width="300" height="400"
        />
        ${discount ? `
          <span class="absolute top-3 right-3 bg-gold text-white text-xs font-bold
            px-2.5 py-1 rounded-full">${discount}٪</span>` : ''}
        ${!in_stock ? `
          <div class="absolute inset-0 bg-white/70 flex items-center justify-center">
            <span class="text-muted text-sm font-medium">ناموجود</span>
          </div>` : ''}
        ${in_stock ? `
          <div class="quick-buy absolute bottom-0 inset-x-0 p-4
            translate-y-full transition-transform duration-400 ease-luxury">
            <button data-product-id="${id}"
              class="quick-buy-btn w-full btn-primary text-xs py-3">
              افزودن به سبد
            </button>
          </div>` : ''}
      </div>

      <div class="p-4 space-y-1.5">
        ${category ? `<p class="text-xs text-muted tracking-wide">${category}</p>` : ''}
        <h3 class="text-sm font-medium text-charcoal line-clamp-2 leading-relaxed">${name}</h3>
        <div class="flex items-center gap-3 pt-1">
          <span class="text-sm font-semibold text-gold">${formattedPrice} تومان</span>
          ${formattedCompare ? `
            <span class="text-xs text-muted line-through">${formattedCompare}</span>` : ''}
        </div>
      </div>
    </a>
  `;

  const qb = card.querySelector('.quick-buy');
  if (qb) {
    card.addEventListener('mouseenter', () =>
      qb.classList.replace('translate-y-full', 'translate-y-0'));
    card.addEventListener('mouseleave', () =>
      qb.classList.replace('translate-y-0', 'translate-y-full'));
  }

  card.querySelector('.quick-buy-btn')?.addEventListener('click', (e) => {
    e.preventDefault();
    e.stopPropagation();
    cart.add({ id, name, price, thumbnail, slug });
    showToast(`${name} به سبد اضافه شد`);
    document.dispatchEvent(new CustomEvent('cart:open'));
  });

  return card;
}

import { cart } from '../store/cart.js';

export function CartDrawer() {
  const drawer  = document.getElementById('cart-drawer');
  const overlay = document.getElementById('cart-overlay');

  function open() {
    renderItems();
    drawer.classList.remove('hidden');
    overlay.classList.remove('hidden');
    requestAnimationFrame(() => {
      drawer.classList.remove('translate-x-full');
      overlay.classList.remove('opacity-0');
      overlay.classList.add('opacity-100');
    });
    document.body.style.overflow = 'hidden';
  }

  function close() {
    drawer.classList.add('translate-x-full');
    overlay.classList.remove('opacity-100');
    overlay.classList.add('opacity-0');
    setTimeout(() => {
      drawer.classList.add('hidden');
      overlay.classList.add('hidden');
      document.body.style.overflow = '';
    }, 350);
  }

  function renderItems() {
    const { items, total } = cart.getState();
    const fmt = n => new Intl.NumberFormat('fa-IR').format(n);

    drawer.className = `
      fixed top-0 right-0 h-full w-full sm:w-96 bg-white z-50
      shadow-2xl flex flex-col
      translate-x-full transition-transform duration-350 ease-luxury
    `;

    drawer.innerHTML = `
      <!-- Header -->
      <div class="flex items-center justify-between p-6 border-b border-nude">
        <h2 class="font-semibold text-charcoal">سبد خرید</h2>
        <button id="close-cart" class="p-2 rounded-full hover:bg-nude transition-colors" aria-label="بستن">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Items -->
      <div class="flex-1 overflow-y-auto p-6 space-y-4">
        ${items.length === 0 ? `
          <div class="flex flex-col items-center justify-center h-full gap-4 text-center">
            <div class="w-16 h-16 rounded-full bg-nude flex items-center justify-center">
              <svg class="w-8 h-8 text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
                  d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
              </svg>
            </div>
            <p class="text-muted text-sm">سبد خرید شما خالی است</p>
            <button id="continue-shopping" class="btn-outline text-xs px-6 py-2.5">
              ادامه خرید
            </button>
          </div>
        ` : items.map(item => `
          <div class="flex gap-4 items-start" data-item-id="${item.id}">
            <img src="${item.thumbnail || '/public/images/placeholder.jpg'}"
              alt="${item.name}" class="w-20 h-24 object-cover rounded-xl bg-nude"
              loading="lazy" />
            <div class="flex-1 space-y-2">
              <p class="text-sm font-medium text-charcoal leading-relaxed">${item.name}</p>
              <p class="text-sm text-gold font-semibold">${fmt(item.price)} تومان</p>
              <!-- Qty controls -->
              <div class="flex items-center gap-3">
                <button data-action="decrease" data-id="${item.id}"
                  class="w-7 h-7 rounded-full border border-nude-dark flex items-center justify-center
                  text-muted hover:border-gold hover:text-gold transition-colors text-sm">−</button>
                <span class="text-sm font-medium w-6 text-center">${item.quantity}</span>
                <button data-action="increase" data-id="${item.id}"
                  class="w-7 h-7 rounded-full border border-nude-dark flex items-center justify-center
                  text-muted hover:border-gold hover:text-gold transition-colors text-sm">+</button>
              </div>
            </div>
            <button data-action="remove" data-id="${item.id}"
              class="p-1.5 text-muted hover:text-red-400 transition-colors mt-1" aria-label="حذف">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M6 18L18 6M6 6l12 12"/>
              </svg>
            </button>
          </div>
        `).join('')}
      </div>

      <!-- Footer -->
      ${items.length > 0 ? `
        <div class="p-6 border-t border-nude space-y-4">
          <div class="flex justify-between items-center">
            <span class="text-sm text-muted">جمع کل</span>
            <span class="font-semibold text-charcoal">${fmt(total)} تومان</span>
          </div>
          <a href="/checkout/" class="btn-primary w-full justify-center">
            ادامه و پرداخت
          </a>
        </div>
      ` : ''}
    `;

    // Events
    drawer.querySelector('#close-cart')?.addEventListener('click', close);
    drawer.querySelector('#continue-shopping')?.addEventListener('click', close);

    drawer.addEventListener('click', (e) => {
      const btn    = e.target.closest('[data-action]');
      if (!btn) return;
      const action = btn.dataset.action;
      const id     = parseInt(btn.dataset.id, 10);
      const item   = cart.getState().items.find(i => i.id === id);

      if (action === 'increase') cart.updateQty(id, (item?.quantity || 0) + 1);
      if (action === 'decrease') cart.updateQty(id, (item?.quantity || 1) - 1);
      if (action === 'remove')   cart.remove(id);

      renderItems(); // re-render drawer contents
    });
  }

  // Global events
  document.addEventListener('cart:open', open);
  overlay.addEventListener('click', close);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') close();
  });
}

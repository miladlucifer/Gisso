import { cart } from '../store/cart.js';

export function Navbar() {
  const el = document.getElementById('navbar');

  function render(count) {
    el.innerHTML = `
      <nav class="glass sticky top-0 z-50 w-full">
        <div class="section-wrapper flex items-center justify-between h-18">

          <!-- Logo -->
          <a href="/" class="flex flex-col leading-none group" aria-label="گیسو - خانه">
            <span class="font-display text-2xl text-gold tracking-widest">Gisoo</span>
            <span class="text-[10px] text-muted tracking-[0.25em] font-light">گیسو</span>
          </a>

          <!-- Desktop Nav -->
          <ul class="hidden md:flex items-center gap-10 list-none text-sm font-medium text-charcoal/80">
            <li><a href="#" class="hover:text-gold transition-colors duration-300">صفحه اصلی</a></li>
            <li><a href="#" class="hover:text-gold transition-colors duration-300">محصولات</a></li>
            <li><a href="#" class="hover:text-gold transition-colors duration-300">درباره ما</a></li>
            <li><a href="#" class="hover:text-gold transition-colors duration-300">تماس</a></li>
          </ul>

          <!-- Actions -->
          <div class="flex items-center gap-4">
            <!-- Search -->
            <button class="p-2 rounded-full hover:bg-nude transition-colors duration-300" aria-label="جستجو">
              <svg class="w-5 h-5 text-charcoal/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
              </svg>
            </button>

            <!-- Cart -->
            <button id="cart-btn"
              class="relative p-2 rounded-full hover:bg-nude transition-colors duration-300"
              aria-label="سبد خرید">
              <svg class="w-5 h-5 text-charcoal/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
                  d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
              </svg>
              ${count > 0 ? `
                <span class="absolute -top-1 -left-1 w-5 h-5 bg-gold text-white text-[10px]
                  font-bold rounded-full flex items-center justify-center">${count}</span>
              ` : ''}
            </button>

            <!-- Mobile menu -->
            <button id="mobile-menu-btn"
              class="md:hidden p-2 rounded-full hover:bg-nude transition-colors"
              aria-label="منو">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
                  d="M4 6h16M4 12h16M4 18h16"/>
              </svg>
            </button>
          </div>
        </div>
      </nav>
    `;

    // Cart button event
    el.querySelector('#cart-btn')?.addEventListener('click', () => {
      document.dispatchEvent(new CustomEvent('cart:open'));
    });

    // Scroll effect
    const nav = el.querySelector('nav');
    window.addEventListener('scroll', () => {
      nav.classList.toggle('shadow-sm', window.scrollY > 20);
    }, { passive: true });
  }

  render(cart.getState().count);
  cart.subscribe(({ count }) => render(count));
}

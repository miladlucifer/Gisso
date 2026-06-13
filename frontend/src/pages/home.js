import { productsApi }  from '../api/products.js';
import { ProductCard }  from '../components/ProductCard.js';
import { setupRevealObserver } from '../utils/dom.js';

export async function loadHomePage() {
  renderHero();
  await renderFeaturedProducts();
  renderBrandStory();
  renderBeautyTips();
  setupRevealObserver();
}

function renderHero() {
  document.getElementById('hero').innerHTML = `
    <section class="relative min-h-screen flex items-center overflow-hidden bg-nude">
      <!-- Decorative -->
      <div class="absolute inset-0 overflow-hidden pointer-events-none">
        <div class="absolute -top-40 -right-40 w-[600px] h-[600px]
          rounded-full bg-gold/8 blur-3xl"></div>
        <div class="absolute -bottom-40 -left-40 w-[500px] h-[500px]
          rounded-full bg-gold-light/20 blur-3xl"></div>
      </div>

      <div class="section-wrapper relative z-10 py-32 grid lg:grid-cols-2 gap-16 items-center w-full">
        <!-- Text -->
        <div class="space-y-8 animate-fade-up" style="animation-fill-mode:both">
          <div class="inline-flex items-center gap-2 text-xs text-gold tracking-[0.3em] uppercase
            bg-gold/8 px-4 py-2 rounded-full border border-gold/20">
            <span class="w-1.5 h-1.5 rounded-full bg-gold animate-pulse"></span>
            کلکسیون پاییز ۱۴۰۵
          </div>
          <h1 class="text-4xl md:text-6xl font-light text-charcoal leading-[1.15]">
            زیبایی‌ای که<br />
            <em class="font-display text-gold not-italic">داستان می‌گوید</em>
          </h1>
          <p class="text-muted leading-loose max-w-md text-base">
            گیسو — انتخاب زنانی که زیبایی را نه تنها می‌بینند، بلکه حس می‌کنند.
            محصولاتی از جنس اصالت و کیفیت.
          </p>
          <div class="flex flex-wrap gap-4 pt-2">
            <a href="/products/" class="btn-primary">
              کشف محصولات
              <svg class="w-4 h-4 rotate-180" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 8l4 4m0 0l-4 4m4-4H3"/>
              </svg>
            </a>
            <a href="/brand/" class="btn-outline">داستان گیسو</a>
          </div>
        </div>

        <!-- Hero Image -->
        <div class="relative animate-fade-up" style="animation-delay:0.2s;animation-fill-mode:both">
          <div class="relative mx-auto w-full max-w-md aspect-[3/4]">
            <div class="absolute inset-0 rounded-3xl bg-gradient-to-br from-nude-dark to-gold/20"></div>
            <img
              src="/public/images/hero-product.jpg"
              alt="محصول ویژه گیسو"
              class="relative z-10 w-full h-full object-cover rounded-3xl"
              fetchpriority="high"
              decoding="async"
              width="400" height="533"
            />
            <!-- Floating badge -->
            <div class="absolute -bottom-4 -right-4 glass rounded-2xl px-5 py-4 shadow-lg z-20">
              <p class="text-xs text-muted mb-1">بهترین‌فروش هفته</p>
              <p class="font-medium text-sm text-charcoal">کرم طلایی رُز</p>
              <p class="text-gold text-sm font-semibold mt-1">۲۸۵,۰۰۰ تومان</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  `;
}

async function renderFeaturedProducts() {
  const section = document.getElementById('featured-products');

  // Skeleton
  section.innerHTML = `
    <div class="section-wrapper py-24">
      <div class="text-center mb-16 reveal">
        <p class="text-xs text-gold tracking-[0.3em] uppercase mb-3">منتخب گیسو</p>
        <h2 class="text-3xl md:text-4xl font-light text-charcoal">محصولات ویژه</h2>
        <div class="divider-gold"></div>
      </div>
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
        ${Array(8).fill(0).map(() => `
          <div class="space-y-3">
            <div class="skeleton aspect-[3/4] rounded-2xl"></div>
            <div class="skeleton h-3 rounded w-3/4"></div>
            <div class="skeleton h-3 rounded w-1/2"></div>
          </div>
        `).join('')}
      </div>
    </div>
  `;

  try {
    const data = await productsApi.featured();
    const products = data.results || data;

    const grid = section.querySelector('.grid');
    grid.innerHTML = '';
    products.forEach(p => grid.appendChild(ProductCard(p)));

    // Re-init observer for new cards
    setupRevealObserver();
  } catch (err) {
    console.error('Products load failed:', err);
    section.querySelector('.grid').innerHTML = `
      <div class="col-span-full text-center py-16 text-muted text-sm">
        خطا در بارگذاری محصولات. لطفاً صفحه را رفرش کنید.
      </div>
    `;
  }
}

function renderBrandStory() {
  document.getElementById('brand-story').innerHTML = `
    <section class="bg-charcoal text-white py-32 overflow-hidden">
      <div class="section-wrapper grid lg:grid-cols-2 gap-20 items-center">
        <div class="relative reveal">
          <div class="aspect-square rounded-3xl overflow-hidden">
            <img src="/public/images/brand-story.jpg" alt="داستان گیسو"
              class="w-full h-full object-cover opacity-80" loading="lazy"
              width="600" height="600" />
          </div>
          <div class="absolute -bottom-6 -left-6 w-48 h-48 rounded-2xl border border-gold/30
            flex items-center justify-center bg-charcoal/80 backdrop-blur-sm">
            <div class="text-center">
              <p class="font-display text-5xl text-gold">۵</p>
              <p class="text-xs text-white/60 tracking-widest mt-1">سال تجربه</p>
            </div>
          </div>
        </div>

        <div class="space-y-8 reveal">
          <p class="text-xs text-gold/80 tracking-[0.3em] uppercase">داستان ما</p>
          <h2 class="text-3xl md:text-4xl font-light leading-relaxed">
            گیسو از اعتقاد به<br/>
            <span class="text-gold">زیبایی اصیل</span> متولد شد
          </h2>
          <div class="divider-gold mx-0"></div>
          <p class="text-white/60 leading-loose text-sm">
            در دنیایی که هر روز با محصولات جدید پر می‌شود، ما باور داریم که زیبایی
            واقعی از درون می‌آید. گیسو پلتفرمی است که این باور را با بهترین
            محصولات دنیا ترکیب می‌کند.
          </p>
          <a href="/brand/" class="btn-outline border-gold/50 text-gold hover:bg-gold hover:text-white">
            بیشتر بخوانید
          </a>
        </div>
      </div>
    </section>
  `;
}

function renderBeautyTips() {
  const tips = [
    { icon: '✦', title: 'روتین صبحگاهی', desc: 'پوست خود را با یک روتین ساده اما مؤثر شروع کنید.' },
    { icon: '◆', title: 'مراقبت از مو',  desc: 'راهنمای کامل برای موهای درخشان و سالم.' },
    { icon: '◇', title: 'آرایش طبیعی',  desc: 'تکنیک‌های آرایش برای ظاهری طبیعی و دلنشین.' },
  ];

  document.getElementById('beauty-tips').innerHTML = `
    <section class="py-24 bg-surface">
      <div class="section-wrapper">
        <div class="text-center mb-16 reveal">
          <p class="text-xs text-gold tracking-[0.3em] uppercase mb-3">دانش زیبایی</p>
          <h2 class="text-3xl md:text-4xl font-light text-charcoal">نکات تخصصی</h2>
          <div class="divider-gold"></div>
        </div>
        <div class="grid md:grid-cols-3 gap-8">
          ${tips.map(tip => `
        <article class="group p-8 rounded-3xl bg-white border border-nude 
                        hover:border-gold/40 transition-all duration-400 
                        cursor-pointer reveal
                        hover:shadow-[0_20px_60px_rgba(201,169,110,0.15)]">


                                    <div class="w-12 h-12 rounded-2xl bg-gold/10 flex items-center justify-center
              text-gold text-xl mb-6 group-hover:bg-gold group-hover:text-white
              transition-all duration-300">
              ${tip.icon}
            </div>
            <h3 class="font-medium text-charcoal mb-3 text-lg">${tip.title}</h3>
            <p class="text-muted text-sm leading-loose">${tip.desc}</p>
            <div class="mt-6 flex items-center gap-2 text-xs text-gold opacity-0
              group-hover:opacity-100 transition-opacity duration-300">
              <span>مطالعه بیشتر</span>
              <svg class="w-3 h-3 rotate-180" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M17 8l4 4m0 0l-4 4m4-4H3"/>
              </svg>
            </div>
          </article>
          `).join('')}
        </div>
      </div>
    </section>
  `;
}

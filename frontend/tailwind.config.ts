/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts}'],
  theme: {
    extend: {
      colors: {
        gold:      '#C9A96E',
        'gold-light': '#E8D5B7',
        surface:   '#FAF8F5',
        nude:      '#F0EBE3',
        charcoal:  '#1A1A1A',
        muted:     '#8A8078',
        'nude-dark': '#D4C4B0',
      },
      fontFamily: {
        persian: ['Vazirmatn', 'sans-serif'],
        display: ['Cormorant Garamond', 'serif'],
      },
      spacing: {
        18: '4.5rem',
        22: '5.5rem',
        30: '7.5rem',
      },
      transitionTimingFunction: {
        luxury: 'cubic-bezier(0.25, 0.46, 0.45, 0.94)',
      },
      animation: {
        'fade-up':    'fadeUp 0.7s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards',
        'slide-in':   'slideIn 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards',
        'shimmer':    'shimmer 2s infinite',
      },
      keyframes: {
        fadeUp: {
          '0%':   { opacity: '0', transform: 'translateY(30px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideIn: {
          '0%':   { transform: 'translateX(100%)' },
          '100%': { transform: 'translateX(0)' },
        },
        shimmer: {
          '0%':   { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
    },
  },
  plugins: [],
};

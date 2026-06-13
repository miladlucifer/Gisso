// Lightweight reactive cart store — no framework needed

const STORAGE_KEY = 'gisoo_cart';

function createCartStore() {
  let _items = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
  const _listeners = new Set();

  function _persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(_items));
  }

  function _notify() {
    _listeners.forEach(fn => fn({ ..._state() }));
  }

  function _state() {
    const count = _items.reduce((s, i) => s + i.quantity, 0);
    const total = _items.reduce((s, i) => s + i.price * i.quantity, 0);
    return { items: [..._items], count, total };
  }

  return {
    getState: _state,

    subscribe(fn) {
      _listeners.add(fn);
      return () => _listeners.delete(fn); // unsubscribe
    },

    add(product) {
      const existing = _items.find(i => i.id === product.id);
      if (existing) {
        existing.quantity += 1;
      } else {
        _items.push({ ...product, quantity: 1 });
      }
      _persist();
      _notify();
    },

    remove(productId) {
      _items = _items.filter(i => i.id !== productId);
      _persist();
      _notify();
    },

    updateQty(productId, qty) {
      if (qty <= 0) return this.remove(productId);
      const item = _items.find(i => i.id === productId);
      if (item) item.quantity = qty;
      _persist();
      _notify();
    },

    clear() {
      _items = [];
      _persist();
      _notify();
    },
  };
}

export const cart = createCartStore();

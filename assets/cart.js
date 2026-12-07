/* ---------- cart ----------------------------------------------------------
   There is no shop behind this control yet: no /cart route and no basket API.
   The button is the entry point, the count is read from localStorage
   ("orr-cart", empty today), and the panel says plainly that the cart is empty
   instead of pretending an order can be placed. The store link keeps the
   ordering path reachable from the header. */
(function () {
  var toggle = document.querySelector('[data-cart-toggle]');
  if (!toggle) return;
  var badge = toggle.querySelector('[data-cart-count]');
  var KEY = 'orr-cart';

  function readCart() {
    try {
      var raw = JSON.parse(window.localStorage.getItem(KEY) || '[]');
      return Array.isArray(raw) ? raw : [];
    } catch (e) { return []; }
  }

  var count = readCart().length;

  function sync() {
    if (badge) {
      badge.textContent = String(count);
      badge.hidden = count === 0;
    }
    toggle.setAttribute('aria-label', count === 1 ? 'Cart, 1 item' : 'Cart, ' + count + ' items');
  }
  sync();

  var panel = document.createElement('div');
  panel.className = 'cart-panel';
  panel.id = 'cartPanel';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'Cart');
  panel.innerHTML =
    '<div class="cart-panel__head">' +
      '<p class="cart-panel__title" data-cart-title>Your cart is empty</p>' +
      '<button class="cart-panel__close" type="button" aria-label="Close cart">Close</button>' +
    '</div>' +
    '<p class="cart-panel__note">Cultures are quoted rather than sold from a cart, because volume, strain and timing change the price. The culture kit is the one fixed-price item, and the store takes that order.</p>' +
    '<a class="btn" href="https://store.orrbiologicals.com/">Build an order in the store</a>';
  if (count > 0) {
    panel.querySelector('[data-cart-title]').textContent = count === 1 ? '1 item' : count + ' items';
  }
  toggle.parentNode.appendChild(panel);

  var closeBtn = panel.querySelector('.cart-panel__close');

  function openPanel() {
    panel.hidden = false;
    toggle.setAttribute('aria-expanded', 'true');
    if (closeBtn) closeBtn.focus();
  }
  function closePanel(returnFocus) {
    if (panel.hidden) return;
    panel.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    if (returnFocus) toggle.focus();
  }

  toggle.addEventListener('click', function (e) {
    e.preventDefault();
    if (panel.hidden) openPanel(); else closePanel(true);
  });
  if (closeBtn) closeBtn.addEventListener('click', function () { closePanel(true); });

  document.addEventListener('click', function (e) {
    if (panel.hidden) return;
    if (panel.contains(e.target) || toggle.contains(e.target)) return;
    closePanel(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) closePanel(true);
  });
})();

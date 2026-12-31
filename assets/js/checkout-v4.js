/* ==========================================================================
   Checkout, Review & Payments step: design reference, no order is placed.

   Choosing a payment method opens its card. Billing address, terms, comments
   and Place Order are asked once, below the cards, for every method.
   [BUILD] Magento repeats these inside each method by default: move them out.
   ========================================================================== */
(function () {
  'use strict';

  var form = document.querySelector('[data-checkout]');
  if (!form) return;

  var hold = form.querySelector('[data-order-hold]');   // new accounts only
  var go = form.querySelector('.cogo');
  var cards = [].slice.call(form.querySelectorAll('[data-pay]'));

  function showHold(on) {
    if (!hold) return;
    hold.hidden = !on;
    go.hidden = on;
    // The order is placed: lock every field. Refresh the page to start again.
    [].forEach.call(form.querySelectorAll('input, textarea'), function (i) { i.disabled = on; });
    if (on) hold.focus();
  }

  function select() {
    showHold(false);
    cards.forEach(function (card) {
      var on = card.querySelector('input[name="payment"]').checked;
      var body = card.querySelector('[data-pay-body]');
      card.classList.toggle('is-active', on);
      if (body) body.hidden = !on;
    });
  }
  cards.forEach(function (card) {
    card.querySelector('input[name="payment"]').addEventListener('change', select);
  });
  select();

  function check(input) {
    var v = input.value.trim();
    var bad = input.type === 'checkbox' ? !input.checked
            : !v || (input.type === 'email' && !/^\S+@\S+\.\S+$/.test(v));
    var err = document.getElementById(input.getAttribute('aria-describedby'));
    input.setAttribute('aria-invalid', bad ? 'true' : 'false');
    if (err) err.hidden = !bad;
    return !bad;
  }

  // Company details only count while Pay On Account is the chosen method.
  function required() {
    return [].filter.call(form.querySelectorAll('[required]'), function (i) {
      return !i.closest('[hidden]');
    });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bad = required().filter(function (i) { return !check(i); });
    if (bad.length) { bad[0].focus(); return; }
    // [BUILD] the order is saved as "Awaiting credit approval"; customer and staff are emailed.
    showHold(form.querySelector('input[name="payment"]:checked').value === 'payonaccount');
  });

  // Once a field has shown an error, clear it as soon as it is put right.
  form.addEventListener('input', function (e) {
    if (e.target.getAttribute('aria-invalid') === 'true') check(e.target);
  });
})();

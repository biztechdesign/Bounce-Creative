/* ==========================================================================
   Checkout, Review & Payments step: design reference, no order is placed.

   Choosing a payment method opens its card. Billing address, terms, comments
   and Place order are asked once, below the cards, for every method.
   [BUILD] Magento repeats these inside each method by default: move them out.
   ========================================================================== */
(function () {
  'use strict';

  var form = document.querySelector('[data-checkout]');
  if (!form) return;

  var hold = form.querySelector('[data-order-hold]');   // new accounts only
  var go = form.querySelector('.cogo');
  var over = form.querySelector('[data-over-credit]');  // order is more than the credit
  var cards = [].slice.call(form.querySelectorAll('[data-pay]'));

  function showHold(on) {
    if (!hold) return;
    hold.hidden = !on;
    go.hidden = on;
    // The order is placed: lock every field. Refresh the page to start again.
    [].forEach.call(form.querySelectorAll('input, textarea'), function (i) { i.disabled = on; });
    if (on) hold.focus();
  }

  // Order Summary: credit rows show only while the credit is being used.
  var sumRows = [].slice.call(document.querySelectorAll('[data-sum-credit]'));
  function syncSummary() {
    var chosen = form.querySelector('input[name="payment"]:checked');
    var box = chosen && chosen.closest('[data-pay]').querySelector('[data-use-credit]');
    sumRows.forEach(function (row) {
      row.hidden = !chosen || row.getAttribute('data-sum-credit') !== chosen.value || !!(box && !box.checked);
    });
  }

  function select() {
    showHold(false);
    cards.forEach(function (card) {
      var on = card.querySelector('input[name="payment"]').checked;
      var body = card.querySelector('[data-pay-body]');
      card.classList.toggle('is-active', on);
      if (body) body.hidden = !on;
    });
    // Not enough credit: no Place order while Pay On Account is chosen.
    if (over) go.querySelector('button').disabled = !over.closest('[hidden]');
    syncSummary();
  }
  cards.forEach(function (card) {
    card.querySelector('input[name="payment"]').addEventListener('change', select);
  });
  select();

  // Pay by Card and Bank Transfer: spend the credit first, pay what is left.
  // One choice shown in both places, so it is kept when the method changes.
  // [BUILD] charge the card, or ask for a transfer, for the remaining amount only.
  var uses = [].slice.call(form.querySelectorAll('[data-use-credit]'));
  function useCredit(on) {
    uses.forEach(function (u) {
      u.checked = on;
      document.getElementById(u.getAttribute('aria-controls')).hidden = !on;
    });
    syncSummary();
  }
  uses.forEach(function (u) {
    u.addEventListener('change', function () { useCredit(u.checked); });
  });
  if (uses.length) useCredit(uses[0].checked);

  // Stand-in for Stripe's own element: card fields show for Card only.
  var stripe = form.querySelector('[data-stripe]');
  if (stripe) {
    var showCard = function () {
      stripe.querySelector('[data-stripe-card]').hidden = !stripe.querySelector('[value="card"]').checked;
    };
    stripe.addEventListener('change', showCard);
    showCard();
  }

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

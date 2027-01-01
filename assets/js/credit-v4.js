/* ==========================================================================
   My credit: the Pay now and Request credit popups. Design reference only,
   no payment is taken and no request is sent.

   [BUILD] Pay now: Stripe checks the card and takes the payment; show the
   message only once it succeeds, then refresh the credit boxes and orders.
   For a bank transfer, staff confirm the money before the credit is cleared.
   [BUILD] Request credit: save the request for staff to approve or reject, then
   email the customer the decision.
   ========================================================================== */
(function () {
  'use strict';

  [].forEach.call(document.querySelectorAll('[data-credit-open]'), function (btn) {
    var dlg = document.getElementById(btn.getAttribute('data-credit-open'));
    var form = dlg.querySelector('form');
    var fields = dlg.querySelector('[data-credit-fields]');
    var done = dlg.querySelector('[data-credit-done]');
    var err = dlg.querySelector('.coerr');
    // Pay now only: the payment cards, as on checkout.
    var cards = [].slice.call(form.querySelectorAll('[data-pay]'));
    var card = form.querySelector('[data-stripe-card]');
    var go = form.querySelector('[data-pay-go]');
    var orders = form.querySelector('[data-pay-orders]');

    function inputs() {
      return [].filter.call(form.querySelectorAll('[required]'), function (i) { return !i.closest('[hidden]'); });
    }
    function bad(i) {
      return !i.value.trim() || (i.type === 'number' && !(i.valueAsNumber > 0 && i.validity.valid));
    }
    function mark(i, on) { i.setAttribute('aria-invalid', on ? 'true' : 'false'); }
    function clear() {
      [].forEach.call(form.querySelectorAll('[required]'), function (i) { i.removeAttribute('aria-invalid'); });
      err.hidden = true;
    }
    function method() {
      cards.forEach(function (c) {
        var on = c.querySelector('input[name="payment"]').checked;
        c.classList.toggle('is-active', on);
        c.querySelector('[data-pay-body]').hidden = !on;
      });
      if (card) card.hidden = !form.querySelector('[name="stripe-method"][value="card"]').checked;
      // A bank transfer is made outside the site, so the button confirms it instead.
      if (go) {
        // Full payment, or the one order chosen.
        var full = form.querySelector('[name="pay-scope"][value="full"]');
        var paying = full.checked ? full : form.querySelector('[name="pay-order"]:checked');
        var amount = paying.getAttribute('data-amount');
        orders.hidden = full.checked;
        [].forEach.call(form.querySelectorAll('[data-pay-amount]'), function (n) { n.textContent = amount; });
        form.querySelector('[data-pay-ref]').textContent = paying.getAttribute('data-ref');
        go.textContent = form.querySelector('[value="banktransfer"]').checked ? go.getAttribute('data-bank-label') : 'Pay ' + amount;
      }
      clear();
    }

    btn.addEventListener('click', function () {
      form.reset();
      method();
      fields.hidden = false;
      done.hidden = true;
      dlg.showModal();
    });

    form.addEventListener('change', function (e) {
      if (e.target.type === 'radio') method();
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var wrong = inputs().filter(function (i) { mark(i, bad(i)); return bad(i); });
      err.hidden = !wrong.length;
      if (wrong.length) { wrong[0].focus(); return; }
      fields.hidden = true;
      done.hidden = false;
      done.focus();
    });

    // Once an error shows, clear it as soon as it is put right.
    form.addEventListener('input', function (e) {
      if (e.target.getAttribute('aria-invalid') !== 'true') return;
      mark(e.target, bad(e.target));
      err.hidden = !form.querySelector('[aria-invalid="true"]');
    });

    dlg.addEventListener('click', function (e) {
      if (e.target === dlg || e.target.closest('[data-credit-close]')) dlg.close();
    });
  });
})();

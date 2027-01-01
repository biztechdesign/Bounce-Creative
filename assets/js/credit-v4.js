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
    var err = dlg.querySelector('.coerr:not([data-pay-orders-err])');
    // Pay now only: the payment cards, as on checkout.
    var cards = [].slice.call(form.querySelectorAll('[data-pay]'));
    var card = form.querySelector('[data-stripe-card]');
    var go = form.querySelector('[data-pay-go]');
    var orders = [].slice.call(form.querySelectorAll('[name="pay-order"]'));
    var ordersErr = form.querySelector('[data-pay-orders-err]');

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
        // Full payment lists every order, with nothing to tick. Pay by order adds up the ticked ones.
        var full = form.querySelector('[name="pay-scope"][value="full"]');
        orders.forEach(function (o) { o.hidden = o.disabled = full.checked; });
        var paying = orders.filter(function (o) { return full.checked || o.checked; });
        var amount = '£' + paying.reduce(function (sum, o) { return sum + Number(o.getAttribute('data-amount')); }, 0)
          .toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        [].forEach.call(form.querySelectorAll('[data-pay-amount]'), function (n) { n.textContent = amount; });
        form.querySelector('[data-pay-ref]').textContent = full.checked ? full.getAttribute('data-ref') :
          paying.map(function (o) { return o.value; }).join(', ') || '-';
        ordersErr.hidden = true;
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
      if (e.target.type === 'radio' || e.target.name === 'pay-order') method();
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var wrong = inputs().filter(function (i) { mark(i, bad(i)); return bad(i); });
      err.hidden = !wrong.length;
      // Pay by order needs at least one order ticked.
      var none = ordersErr && !orders[0].disabled && !orders.some(function (o) { return o.checked; });
      if (none) { ordersErr.hidden = false; orders[0].focus(); return; }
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

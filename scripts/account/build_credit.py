#!/usr/bin/env python3
"""Generate the My credit account page (Pay On Account, 30 days credit).

    account-credit-v4.html

Uses the account shell from build.py: credit boxes laid out like Points and
rewards, then the orders table with the live My orders columns plus time and
credit used. Writes only this page, so the other account pages are untouched.

    python scripts/account/build_credit.py
"""

import importlib.util

import build
from build import ROOT, esc, icon, shell

# The card fields are the checkout's own, so both always look the same.
_spec = importlib.util.spec_from_file_location("checkout_build", ROOT / "scripts" / "checkout" / "build.py")
checkout = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checkout)

# Sample data. The orders add up to the spent credit, and what remains is the
# available credit shown at checkout (checkout-account-approved-v4.html).
TOTAL = 5000.00
SHIP_TO = "Mr Anjana Solanki"
ORDERS = [
    {"id": "000000741", "date": "28/12/2026", "time": "14:32", "total": 1245.60, "status": "Pending"},
    {"id": "000000740", "date": "15/12/2026", "time": "10:05", "total": 1078.90, "status": "Pending"},
    {"id": "000000739", "date": "07/12/2026", "time": "16:48", "total": 675.50, "status": "Pending"},
]
# Credit already repaid, newest first. These orders are settled, so they are not
# in ORDERS and do not count towards the spent credit.
PAYMENTS = [
    {"date": "12/12/2026", "time": "11:20", "order": "000000728", "method": "Pay by Card", "amount": 864.00},
    {"date": "27/11/2026", "time": "09:45", "order": "000000715", "method": "Bank Transfer Payment", "amount": 1320.50},
    {"date": "05/11/2026", "time": "15:10", "order": "000000702", "method": "Pay By Bank App", "amount": 492.30},
]

CLOCK = ('<svg class="ic" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
         '<circle cx="12" cy="12" r="10"/><path d="M12 8v4l2.5 2.5"/></svg>')


def money(v):
    return f"&pound;{v:,.2f}"


def box(label, value, sub, hero=False):
    return f"""            <article class="stat{" stat--hero" if hero else ""}">
              <span class="stat__t">{label}</span>
              <b class="stat__v">{money(value)}</b>
              <span class="stat__sub">{sub}</span>
            </article>"""


def row(o):
    return f"""                <tr>
                  <td data-label="Order #"><b>{o["id"]}</b></td>
                  <td data-label="Date">{o["date"]}</td>
                  <td data-label="Time">{o["time"]}</td>
                  <td data-label="Ship to">{esc(SHIP_TO)}</td>
                  <td data-label="Order total">{money(o["total"])}</td>
                  <td data-label="Credit used"><b>{money(o["total"])}</b></td>
                  <td data-label="Status"><span class="status">{CLOCK}{o["status"]}</span></td>
                  <td class="acct-table__acts">
                    <a href="#" class="acct-ico" aria-label="View order {o["id"]}">{icon("i-eye", 20)}</a>
                  </td>
                </tr>"""


def payment_row(p):
    return f"""                <tr>
                  <td data-label="Date">{p["date"]}</td>
                  <td data-label="Time">{p["time"]}</td>
                  <td data-label="Order #"><b>{p["order"]}</b></td>
                  <td data-label="Payment method">{p["method"]}</td>
                  <td data-label="Amount paid"><b>{money(p["amount"])}</b></td>
                  <td data-label="Status"><span class="status status--ok">{icon("i-check", 13)}Paid</span></td>
                </tr>"""


def payment_history():
    return f"""
          <section class="acct-sec" aria-labelledby="ph-h">
            <div class="acct-sec__head">
              <h2 id="ph-h">Payment history</h2>
            </div>
            <div class="acct-scroll"><table class="acct-table">
              <thead>
                <tr>
                  <th scope="col">Date</th>
                  <th scope="col">Time</th>
                  <th scope="col">Order #</th>
                  <th scope="col">Payment method</th>
                  <th scope="col">Amount paid</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(payment_row(p) for p in PAYMENTS)}
              </tbody>
            </table></div>
          </section>"""


def popup(pid, title, fields, done_t, done_p, note=""):
    """One popup: the fields, then a success message in their place."""
    return f"""
          <dialog class="qmodal crdlg" id="{pid}" aria-labelledby="{pid}-t">
            <form class="qmodal__form" novalidate>
              <div class="qmodal__head">
                <h2 class="qmodal__t" id="{pid}-t">{title}</h2>
                <button class="qmodal__x" type="button" data-credit-close aria-label="Close">{icon("i-close", 18)}</button>
              </div>
              <div class="crdlg__fields" data-credit-fields>
{fields}
              </div>
              <div class="crdlg__done" data-credit-done role="status" tabindex="-1" hidden>
                {icon("i-check", 22)}
                <div><p class="crdlg__done-t">{done_t}</p><p>{done_p}</p></div>
              </div>{note}
            </form>
          </dialog>"""


def pay_scope(due):
    """Full payment, or the orders ticked. Oldest order first, as it is due first.

    One list for both: full payment shows it without the checkboxes."""
    orders = "".join(f"""
                    <label class="cocheck crpay__order"><input type="checkbox" name="pay-order" value="{o["id"]}" data-amount="{o["total"]:.2f}"{" checked" if i == 0 else ""} disabled hidden>
                      <span>Order {o["id"]} <small>{o["date"]}</small></span><b>{money(o["total"])}</b></label>"""
                     for i, o in enumerate(reversed(ORDERS)))
    return f"""                <fieldset class="crpay">
                  <legend class="co__h">What would you like to pay?</legend>
                  <div class="crpay__opts">
                    <label class="paym__t crpay__opt"><input type="radio" name="pay-scope" value="full" data-ref="{checkout.BANK_UK[5][1]}" checked><span>Full payment <small>All {len(ORDERS)} unpaid orders</small></span></label>
                    <label class="paym__t crpay__opt"><input type="radio" name="pay-scope" value="order"><span>Pay by order <small>Choose one or more orders</small></span></label>
                  </div>
                  <div class="crpay__orders" role="group" aria-label="Unpaid orders" data-pay-orders>{orders}
                  </div>
                  <span class="coerr" role="alert" data-pay-orders-err hidden>Please choose at least one order.</span>
                </fieldset>
"""


def pay_popup(due):
    # Same bank details as checkout; amount and reference follow what is being paid.
    bank = [*checkout.BANK_UK[:4], ("Amount", f"<span data-pay-amount>{money(due)}</span>"),
            ("Reference", f"<span data-pay-ref>{checkout.BANK_UK[5][1]}</span>")]
    return popup("pay-credit", "Pay now", f"""{pay_scope(due)}                <div>
                  <h3 class="co__h">Payment Method</h3>
{checkout.pay_by_card(element=checkout.stripe_element(more="", req=" required"), chosen=True)}{checkout.bank_transfer(uk=bank)}                </div>
                <span class="coerr" role="alert" hidden>Please enter your card details.</span>
                <div class="crdlg__foot">
                  <dl class="crdlg__due" aria-live="polite"><dt>Amount to pay</dt><dd data-pay-amount>{money(due)}</dd></dl>
                  <button class="btn btn--solid" type="submit" data-pay-go data-bank-label="Confirm bank transfer">Pay {money(due)}</button>
                </div>""",
                 "Payment submitted", "Thank you. We will email you once your payment is confirmed.")


def request_popup():
    return popup("request-credit", "Request credit", """                <div class="qfield">
                  <label class="qfield__t" for="credit-amount">Credit amount required (&pound;)&nbsp;<b class="req" aria-hidden="true">*</b></label>
                  <input type="number" id="credit-amount" name="credit-amount" min="1" step="0.01" inputmode="decimal" required aria-describedby="credit-amount-e credit-note">
                  <span class="coerr" id="credit-amount-e" role="alert" hidden>Please enter the credit amount you need.</span>
                </div>
                <button class="btn btn--solid" type="submit">Submit request</button>""",
                 "Request submitted", "We have received your credit request.",
                 """
              <p class="crdlg__note" id="credit-note">We will review your request and email you to let you know if it is approved or rejected. If it is approved, your total credit will increase on this page.</p>""")


def credit_page():
    spent = sum(o["total"] for o in ORDERS)
    main = f"""          <div class="stats">
{box("Total credit", TOTAL, "Your approved credit limit", hero=True)}
{box("Spent credit", spent, "Used on your orders")}
{box("Remaining credit", TOTAL - spent, "Left to use at checkout")}
          </div>

          <div class="cract">
            <button class="btn btn--solid btn--sm" type="button" data-credit-open="pay-credit">Pay now</button>
            <button class="btn btn--outline btn--sm" type="button" data-credit-open="request-credit">Request credit</button>
          </div>

          <section class="acct-sec" aria-labelledby="co-h">
            <div class="acct-sec__head">
              <h2 id="co-h">Credit orders</h2>
            </div>
            <div class="acct-scroll"><table class="acct-table">
              <thead>
                <tr>
                  <th scope="col">Order #</th>
                  <th scope="col">Date</th>
                  <th scope="col">Time</th>
                  <th scope="col">Ship to</th>
                  <th scope="col">Order total</th>
                  <th scope="col">Credit used</th>
                  <th scope="col">Status</th>
                  <th scope="col" class="acct-table__acts">View</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(row(o) for o in ORDERS)}
              </tbody>
            </table></div>
          </section>
{payment_history()}
{pay_popup(spent)}
{request_popup()}"""

    # "My credit" joins the menu under Points and rewards, on this page only.
    at = [k for k, _, _ in build.NAV].index("rewards") + 1
    build.NAV.insert(at, ("credit", "My credit", "account-credit-v4.html"))

    html = shell(
        {"title": "My credit | My account | Bounce Creative Designs",
         "h1": 'My <span class="hl">credit.</span>'},
        "credit",
        [("My account", "account-address-v4.html"), ("My credit", None)],
        "", main)

    # The links the other account pages already carry.
    for old, new in [
        ('<a href="#">Account information</a>', '<a href="account-address-v4.html">Account information</a>'),
        ('<a href="#" class="acct-nav__out">', '<a href="login-v4.html" class="acct-nav__out">'),
        ('<nav class="acct-nav"', '<nav class="acct-nav acct-nav--edge"'),
        ('<link rel="stylesheet" href="assets/css/account-v4.css?v=6">',
         '<link rel="stylesheet" href="assets/css/checkout-v4.css?v=12">\n'
         '<link rel="stylesheet" href="assets/css/account-v4.css?v=15">'),
        ('<script src="assets/js/account-v4.js?v=3"></script>',
         '<script src="assets/js/account-v4.js?v=3"></script>\n<script src="assets/js/credit-v4.js?v=5"></script>'),
    ]:
        assert html.count(old) == 1, old
        html = html.replace(old, new)
    return html


if __name__ == "__main__":
    out = ROOT / "account-credit-v4.html"
    out.write_text(credit_page(), encoding="utf-8")
    print(f"wrote {out.name}  ({out.stat().st_size:,} bytes)")

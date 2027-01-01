#!/usr/bin/env python3
"""Generate the checkout's Review & Payments step with Pay On Account.

On the site this is one page. The flow asks "Is the account already
approved?", so the design shows each answer as its own page:

    checkout-account-new-v4.html        No  - company details form, order held
    checkout-account-approved-v4.html   Yes - no form, available credit shown
    checkout-account-partial-v4.html    Yes - but the order is more than the credit:
                                        pay another way, using the credit if wanted
    checkout-account-overdue-v4.html    Yes - but a past order was not paid in 30 days:
                                        no method can be used until it is cleared

Everything except the Pay On Account card mirrors the live checkout.

    python scripts/checkout/build.py
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
PDP = ROOT / "scripts" / "pdp"

# The checkout has its own short header: take only the skip link and icons.
CHROME = (PDP / "_chrome.html").read_text(encoding="utf-8")
SPRITE = CHROME.split("<!-- ============ ANNOUNCEMENT", 1)[0]

# Shared footer, without the shop scripts and the Spin & Win widget.
FOOTER = (PDP / "_footer.html").read_text(encoding="utf-8").replace("</main>\n", "", 1)
FOOTER = re.sub(r"<!-- SPIN:START.*?SPIN:END -->\n?", "", FOOTER, flags=re.S)
FOOTER = re.sub(r'<script src="assets/js/(?:a11y|mega|quote-artwork|pdp)-v4\.js\?v=\d+"></script>\n', "", FOOTER)
FOOTER = FOOTER.replace("</body>", '<script src="assets/js/checkout-v4.js?v=7"></script>\n</body>')

VAT = 0.20

# Sample content
ITEM = {
    "name": "CARRO Folding Crate Container Trolley",
    "img": "assets/img/products/office/carro-folding-crate-trolley.jpg",
    "cfg": [("Print Area", "Front Upper : 30 x 80"), ("Print Type", "Screen Printing"), ("Max Colours", "1")],
    "qty": 25,
    "each": 22.79,
}
SHIPPING = 35.00
CREDIT = 2000.00      # sample available credit on the approved account
CREDIT_PARTIAL = 200.00  # sample credit that does not cover the order
ADDRESS = "Mr John Doe<br>1 Example Street<br>London, SE15 1PD<br>United Kingdom<br>020 7946 0000"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def icon(name, size):
    return (f'<svg class="ic" width="{size}" height="{size}" aria-hidden="true">'
            f'<use href="#{name}"/></svg>')


PENCIL = ('<svg class="ic" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
          'stroke-width="1.5" stroke-linejoin="round" aria-hidden="true">'
          '<path d="M4 20l1.2-4.8L16.4 4a2 2 0 0 1 2.8 0l.8.8a2 2 0 0 1 0 2.8L8.8 18.8 4 20ZM14 6.4l3.6 3.6"/></svg>')

REQ = '<b class="req" aria-hidden="true">*</b>'


def money(v):
    return f"&pound;{v:,.2f}"


def optional(label, name):
    return f"""                    <div class="qfield">
                      <label class="qfield__t" for="{name}">{label}</label>
                      <input type="text" id="{name}" name="{name}">
                    </div>"""


def field(label, name, kind, autocomplete, error):
    ac = f' autocomplete="{autocomplete}"' if autocomplete else ""
    return f"""                    <div class="qfield">
                      <label class="qfield__t" for="{name}">{label}&nbsp;{REQ}</label>
                      <input type="{kind}" id="{name}" name="{name}" required{ac} aria-describedby="{name}-e">
                      <span class="coerr" id="{name}-e" hidden>{error}</span>
                    </div>"""


def account_new():
    """Not approved yet: the details the credit check needs."""
    fields = "\n".join([
        field("Company name", "company-name", "text", "organization", "Please enter your company name."),
        field("Company number", "company-number", "text", "", "Please enter your company number."),
        optional("Company VAT (if applicable)", "company-vat"),
        field("Accounts email address", "accounts-email", "email", "email", "Please enter a valid email address."),
        field("Accounts contact name", "accounts-name", "text", "name", "Please enter your accounts contact name."),
        field("Accounts phone number", "accounts-phone", "tel", "tel", "Please enter your accounts phone number."),
    ])
    return f"""                <div class="poa">
                  <p class="poa__note">{icon("i-eye", 16)}<span><b>Your order will be on hold until your account is approved.</b> We check your credit first, then email you.</span></p>
                  <h3 class="poa__h">Company details</h3>
                  <div class="poa__grid">
{fields}
                  </div>
                </div>"""


def account_approved():
    """Approved: nothing to fill in, only the credit left to spend."""
    return f"""                <div class="poa">
                  <p class="poa__note">{icon("i-check", 16)}<span><b>Your account is approved.</b> Place your order now and pay within 30 days.</span></p>
                  <dl class="poa__credit"><dt>Available credit</dt><dd>{money(CREDIT)}</dd></dl>
                </div>"""


ALERT = ('<svg class="ic" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="1.5" stroke-linecap="round" aria-hidden="true">'
         '<circle cx="12" cy="12" r="10"/><path d="M12 7v6M12 16.5v.01"/></svg>')


def account_partial():
    """Approved, but the order is more than the credit left: send them to another method."""
    return f"""                <div class="poa">
                  <p class="poa__note poa__note--over" data-over-credit role="status">{ALERT}<span><b>Your order total is more than your available credit.</b> Please choose another available payment method to place your order.</span></p>
                  <dl class="poa__credit"><dt>Available credit</dt><dd>{money(CREDIT_PARTIAL)}</dd></dl>
                </div>"""


BRANDS = """<span class="stripe__brands" aria-hidden="true">
                          <svg width="26" height="17" viewBox="0 0 26 17"><rect width="26" height="17" rx="2" fill="#00579F"/><text x="13" y="11.8" text-anchor="middle" font-family="Arial,sans-serif" font-size="8" font-weight="700" font-style="italic" fill="#fff">VISA</text></svg>
                          <svg width="26" height="17" viewBox="0 0 26 17"><rect width="26" height="17" rx="2" fill="#252525"/><circle cx="10" cy="8.5" r="5" fill="#EB001B"/><circle cx="16" cy="8.5" r="5" fill="#F79E1B" fill-opacity=".9"/></svg>
                          <svg width="26" height="17" viewBox="0 0 26 17"><rect width="26" height="17" rx="2" fill="#0690D4"/><text x="13" y="11.2" text-anchor="middle" font-family="Arial,sans-serif" font-size="6.5" font-weight="700" fill="#fff">AMEX</text></svg>
                          <svg width="26" height="17" viewBox="0 0 26 17"><rect width="26" height="17" rx="2" fill="#fff"/><path d="M2 0h6.7v17H0V2a2 2 0 0 1 2-2Z" fill="#0E6FB8"/><path d="M8.7 0h8.6v17H8.7Z" fill="#D8232A"/><path d="M17.3 0H24a2 2 0 0 1 2 2v15h-8.7Z" fill="#3B9C3A"/><text x="13" y="11.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.5" font-weight="700" letter-spacing="2.4" fill="#fff">JCB</text></svg>
                        </span>"""


def use_credit(by, pid):
    """Order over the credit: the choice to spend the credit first."""
    left = order_total() - CREDIT_PARTIAL
    return f"""                <div class="cocredit">
                  <label class="cocheck"><input type="checkbox" name="use-credit" data-use-credit aria-controls="{pid}"><span>Use my available credit ({money(CREDIT_PARTIAL)})</span></label>
                  <dl class="cocredit__split" id="{pid}" data-credit-split aria-live="polite" hidden>
                    <div><dt>Credit used</dt><dd>-{money(CREDIT_PARTIAL)}</dd></div>
                    <div class="cocredit__due"><dt>Left to pay by {by}</dt><dd>{money(left)}</dd></div>
                  </dl>
                </div>

"""


REVOLUT = """                  <div class="stripe__row">
                    <label class="stripe__t"><input type="radio" name="stripe-method" value="revolut"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><rect width="16" height="16" rx="2" fill="#191C1F"/><path d="M5.5 12.5v-9h3a2.4 2.4 0 0 1 0 4.8h-1l3 4.2" fill="none" stroke="#fff" stroke-width="1.6"/></svg><span>Revolut Pay</span></label>
                  </div>
"""


def stripe_element(more=REVOLUT, req=""):
    """Stand-in for Stripe's Payment Element; My credit's Pay now popup uses it too."""
    return f"""                <div class="stripe" data-stripe>
                  <div class="stripe__row">
                    <label class="stripe__t"><input type="radio" name="stripe-method" value="card" checked><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M0 4a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v1H0V4Zm0 3h16v5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V7Zm3 3v1.5h3V10H3Z"/></svg><span>Card</span></label>
                    <div class="stripe__body" data-stripe-card>
                      <div class="stripe__grid">
                        <label class="stripe__f stripe__f--num"><span>Card number</span>
                          <span class="stripe__in"><input type="text" inputmode="numeric" autocomplete="off" placeholder="1234 1234 1234 1234"{req}>{BRANDS}</span></label>
                        <label class="stripe__f"><span>Expiry date</span>
                          <span class="stripe__in"><input type="text" inputmode="numeric" autocomplete="off" placeholder="MM / YY"{req}></span></label>
                        <label class="stripe__f"><span>Security code</span>
                          <span class="stripe__in"><input type="text" inputmode="numeric" autocomplete="off" placeholder="CVC"{req}><svg width="22" height="16" viewBox="0 0 22 16" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><rect x="1" y="1" width="20" height="14" rx="2"/><path d="M1 5h20M12 11h1M15 11h1M18 11h.5"/></svg></span></label>
                      </div>
                      <label class="stripe__save"><input type="checkbox"><span>Save my information for faster checkout</span></label>
                    </div>
                  </div>
                  <div class="stripe__row">
                    <label class="stripe__t"><input type="radio" name="stripe-method" value="bank"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0 0 4v2h16V4L8 0ZM2 7h2v5H2V7Zm5 0h2v5H7V7Zm5 0h2v5h-2V7ZM0 13h16v2H0v-2Z"/></svg><span>Pay By Bank App</span></label>
                  </div>
{more}                </div>
"""


def pay_by_card(credit="", element=None, chosen=False):
    """The live Pay by Card block.
    [BUILD] .stripe stands in for Stripe's own Payment Element: keep the live one."""
    active, checked, closed = (" is-active", " checked", "") if chosen else ("", "", " hidden")
    return f"""          <!-- ============ PAY BY CARD: as live ============ -->
          <div class="paym{active}" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="stripe_payments"{checked}><span>Pay by Card</span></label>
            <div class="paym__body" data-pay-body{closed}>
{credit}{element or stripe_element()}            </div>
          </div>

"""


# Same rows as the staging checkout, which still holds placeholders.
# [BUILD] these come from Magento's Bank Transfer instructions.
BANK_UK = [("Account name", "[Company account name]"), ("Bank name", "[Bank name]"), ("Sort code", "[00-00-00]"),
           ("Account number", "[00000000]"), ("Amount", "[Amount due]"), ("Reference", "[Order number]")]
BANK_ABROAD = [("IBAN", "[IBAN]"), ("BIC / SWIFT", "[BIC]")]


def bank_rows(rows):
    return "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)


def bank_transfer(closed=False, uk=BANK_UK, credit=""):
    body = "" if closed else f"""
            <div class="paym__body" data-pay-body hidden>
{credit}                <dl class="cobank">{bank_rows(uk)}</dl>
                <h3 class="cobank__h">For payments from outside the UK</h3>
                <dl class="cobank">{bank_rows(BANK_ABROAD)}</dl>
            </div>"""
    return f"""          <!-- ============ BANK TRANSFER PAYMENT: as staging ============ -->
          <div class="paym" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="banktransfer"><span>Bank Transfer Payment</span></label>{body}
          </div>

"""


def card_closed():
    return """          <div class="paym" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="stripe_payments"><span>Pay by Card</span></label>
          </div>

"""


def overdue():
    """Not paid within 30 days: said first, above everything it locks.
    [BUILD] also refuse the order on the server, not only in the page."""
    return f"""        <div class="cohold cohold--overdue" role="alert">
          {ALERT.replace('width="16" height="16"', 'width="20" height="20"')}
          <div>
            <p class="cohold__t">Your account payment is overdue</p>
            <p>Your credit was not paid within 30 days, so you cannot place a new order with any payment method. Please clear your outstanding credit to order again.</p>
            <a class="btn btn--solid btn--sm cohold__cta" href="account-credit-v4.html">Pay now</a>
          </div>
        </div>

        <fieldset class="colock" disabled>
"""


def on_hold():
    """Not approved yet: what Place order answers with (flow: "Order on hold")."""
    return f"""
                  <div class="cohold" data-order-hold role="status" tabindex="-1" hidden>
                    {icon("i-eye", 20)}
                    <div>
                      <p class="cohold__t">Order on hold: awaiting approval</p>
                      <p>We have emailed you a copy of your order. We will check your credit and email you again once your account is approved.</p>
                    </div>
                  </div>"""


def shared(after=""):
    """Asked once, below the payment methods, whichever one is chosen."""
    return f"""                <div class="codone">
                  <label class="cocheck"><input type="checkbox" name="billing-same" checked><span>My billing and shipping address are the same</span></label>
                  <address class="cobill">{ADDRESS}</address>

                  <div class="coagree">
                    <label class="cocheck">
                      <input type="checkbox" name="agreement" required aria-describedby="agreement-e">
                      <span><a href="#">terms &amp; condition</a> {REQ}</span>
                    </label>
                    <span class="coerr" id="agreement-e" hidden>Please accept the terms &amp; condition.</span>
                  </div>

                  <label class="qfield qfield--msg"><span class="qfield__t">Comments</span>
                    <textarea name="comments" placeholder="Enter comments here"></textarea></label>

                  <h3 class="cosub">Confirm Order</h3>
                  <label class="cocheck"><input type="checkbox" name="newsletter"><span>Yes please I'd like to hear about offers and services</span></label>
                  <div class="cogo"><button class="btn btn--solid" type="submit">Place order</button></div>{after}
                </div>"""


def order_total():
    sub = ITEM["qty"] * ITEM["each"]
    return sub + SHIPPING + round((sub + SHIPPING) * VAT, 2)


def summary_credit(when, used, label):
    """Credit rows in the summary, shown only while the credit is being used.
    when: the payment method they belong to. If it has a "use my available credit" box, that must be ticked too."""
    return f"""
              <div class="cotot__c" data-sum-credit="{when}" hidden><dt>Credit used</dt><dd>-{money(used)}</dd></div>
              <div class="cotot__g" data-sum-credit="{when}" hidden><dt>{label}</dt><dd>{money(order_total() - used)}</dd></div>"""


def summary_approved():
    return summary_credit("payonaccount", order_total(), "Left to pay now")


def summary_partial():
    return (summary_credit("stripe_payments", CREDIT_PARTIAL, "Left to pay by card")
            + summary_credit("banktransfer", CREDIT_PARTIAL, "Left to pay by bank transfer"))


def summary(credit=""):
    sub = ITEM["qty"] * ITEM["each"]
    tax = round((sub + SHIPPING) * VAT, 2)
    total = money(order_total())
    cfg = "".join(f"<div><dt>{k}:</dt><dd>{v}</dd></div>" for k, v in ITEM["cfg"])
    return f"""        <aside aria-label="Your order">
          <section class="copanel cosum" aria-labelledby="sum-h">
            <h2 class="cosum__t" id="sum-h">Order Summary</h2>
            <div class="cosum__cols" aria-hidden="true"><span>Product</span><span>Qty</span><span>Total</span></div>
            <div class="coitem">
              <img src="{ITEM["img"]}" alt="" width="700" height="700">
              <div>
                <p class="coitem__n">{esc(ITEM["name"])}</p>
                <dl class="coitem__cfg">{cfg}</dl>
              </div>
              <span class="coitem__q">{ITEM["qty"]}</span>
              <span class="coitem__p">{money(sub)}</span>
            </div>
            <div class="cologo">
              <img src="assets/img/logo/bounce-badge.svg" alt="Uploaded logo" width="80" height="48">
              <p>LOGO <a href="#">CLICK HERE</a></p>
            </div>
            <ul class="coincl">
              <li>A Professional production proof included</li>
              <li>Artwork file check included</li>
            </ul>
            <p class="coterms"><a href="#">Terms and Conditions</a></p>
            <dl class="cotot">
              <div><dt>Cart Subtotal</dt><dd>{money(sub)}</dd></div>
              <div><dt>Shipping <small>- 3 - 5 days</small></dt><dd>{money(SHIPPING)}</dd></div>
              <div><dt>Tax</dt><dd>{money(tax)}</dd></div>
              <div class="cotot__g"><dt>Order Total Incl. Tax</dt><dd>{total}</dd></div>
              <div class="cotot__g"><dt>Order total</dt><dd>{total}</dd></div>{credit}
            </dl>
          </section>

          <section class="copanel" aria-label="Delivery">
            <div class="coship__t"><h2 class="co__h">Ship To:</h2><a href="#" aria-label="Edit delivery address">{PENCIL}</a></div>
            <address>{ADDRESS}</address>
            <div class="coship__t"><h2 class="co__h">Shipping Method:</h2><a href="#" aria-label="Edit shipping method">{PENCIL}</a></div>
            <p>Standard Delivery - 3 - 5 days</p>
          </section>
        </aside>"""


def page(title, account, after, card="", lock="", credit="", bank=""):
    # account is empty on the overdue page: nothing is chosen and nothing opens.
    body = f"""
            <div class="paym__body" data-pay-body>
{account}
            </div>""" if account else ""
    active, checked = (" is-active", " checked") if account else ("", "")
    end = "        </fieldset>\n" if lock else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Bounce Creative Designs</title>
<meta name="robots" content="noindex, nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Manrope:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style-v4.css?v=122">
<link rel="stylesheet" href="assets/css/pdp-v4.css?v=72">
<link rel="stylesheet" href="assets/css/checkout-v4.css?v=12">
{SPRITE}<header class="cohdr">
  <div class="wrap">
    <a href="index-v4.html" class="logo" aria-label="Bounce Creative Designs, home">
      <img src="assets/img/logo/bounce-lockup-light.svg?v=2" alt="Bounce Creative Designs" width="280" height="68">
    </a>
    <p class="cohdr__help"><span>Having some issues?</span>Get in touch: <a href="tel:+442083189603">020 8318 9603</a></p>
  </div>
</header>

<main id="main" tabindex="-1">
  <div class="wrap">
    <div class="cohead">
      <span class="eyebrow">Your order</span>
      <h1>Secure Checkout<span class="hl">.</span></h1>
    </div>

    <ol class="costeps" aria-label="Checkout steps">
      <li>Personal</li>
      <li>Shipping</li>
      <li aria-current="step">Review &amp; Payments</li>
    </ol>

    <div class="co">
      <div class="copanel">
{lock}        <details class="codisc">
          <summary><span class="co__h" role="heading" aria-level="2">Apply Discount Code</span>{icon("i-chevron", 16)}</summary>
          <div class="codisc__row">
            <input type="text" name="discount" aria-label="Discount code" placeholder="Enter discount code">
            <button class="btn btn--solid btn--sm" type="button">Apply discount</button>
          </div>
        </details>

        <form data-checkout novalidate aria-labelledby="pay-h">
          <h2 class="co__h" id="pay-h">Payment Method</h2>

          <div class="paym" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="cashondelivery"><span>Cash On Delivery</span></label>
          </div>

          <!-- ============ NEW: PAY ON ACCOUNT ============ -->
          <div class="paym{active}" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="payonaccount"{checked}><span>Pay On Account <small>30 days credit</small></span></label>{body}
          </div>

{card}{bank}          <!-- ============ ONCE FOR EVERY METHOD ============ -->
{shared(after)}
        </form>
{end}      </div>

{summary(credit)}
    </div>
  </div>
</main>
{FOOTER}"""


PAGES = [
    ("checkout-account-new-v4.html", "Checkout: Pay On Account, not approved yet", account_new, on_hold, pay_by_card, str, str, bank_transfer),
    ("checkout-account-approved-v4.html", "Checkout: Pay On Account, approved", account_approved, str, pay_by_card, str, summary_approved, bank_transfer),
    ("checkout-account-partial-v4.html", "Checkout: Pay On Account, order over credit", account_partial, str,
     lambda: pay_by_card(use_credit("card", "credit-split-card")), str, summary_partial,
     lambda: bank_transfer(credit=use_credit("bank transfer", "credit-split-bank"))),
    ("checkout-account-overdue-v4.html", "Checkout: Pay On Account, payment overdue", str, str, card_closed, overdue, str,
     lambda: bank_transfer(closed=True)),
]


def main():
    for name, title, account, after, card, lock, credit, bank in PAGES:
        out = ROOT / name
        out.write_text(page(title, account(), after(), card(), lock(), credit(), bank()), encoding="utf-8")
        print(f"wrote {name}  ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

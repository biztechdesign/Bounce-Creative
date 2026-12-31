#!/usr/bin/env python3
"""Generate the checkout's Review & Payments step with Pay On Account.

On the site this is one page. The flow asks "Is the account already
approved?", so the design shows each answer as its own page:

    checkout-account-new-v4.html        No  - company details form, order held
    checkout-account-approved-v4.html   Yes - no form, available credit shown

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
FOOTER = FOOTER.replace("</body>", '<script src="assets/js/checkout-v4.js?v=3"></script>\n</body>')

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
        field("Accounts email address", "accounts-email", "email", "email", "Please enter a valid email address."),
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


def on_hold():
    """Not approved yet: what Place Order answers with (flow: "Order on hold")."""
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
                  <div class="cogo"><button class="btn btn--solid" type="submit">Place Order</button></div>{after}
                </div>"""


def summary():
    sub = ITEM["qty"] * ITEM["each"]
    tax = round((sub + SHIPPING) * VAT, 2)
    total = money(sub + SHIPPING + tax)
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
              <div class="cotot__g"><dt>Order total</dt><dd>{total}</dd></div>
            </dl>
          </section>

          <section class="copanel" aria-label="Delivery">
            <div class="coship__t"><h2 class="co__h">Ship To:</h2><a href="#" aria-label="Edit delivery address">{PENCIL}</a></div>
            <address>{ADDRESS}</address>
            <div class="coship__t"><h2 class="co__h">Shipping Method:</h2><a href="#" aria-label="Edit shipping method">{PENCIL}</a></div>
            <p>Standard Delivery - 3 - 5 days</p>
          </section>
        </aside>"""


def page(title, account, after):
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
<link rel="stylesheet" href="assets/css/checkout-v4.css?v=5">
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
        <details class="codisc">
          <summary><span class="co__h" role="heading" aria-level="2">Apply Discount Code</span>{icon("i-chevron", 16)}</summary>
          <div class="codisc__row">
            <input type="text" name="discount" aria-label="Discount code" placeholder="Enter discount code">
            <button class="btn btn--solid btn--sm" type="button">Apply Discount</button>
          </div>
        </details>

        <form data-checkout novalidate aria-labelledby="pay-h">
          <h2 class="co__h" id="pay-h">Payment Method</h2>

          <div class="paym" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="cashondelivery"><span>Cash On Delivery</span></label>
          </div>

          <!-- ============ NEW: PAY ON ACCOUNT ============ -->
          <div class="paym is-active" data-pay>
            <label class="paym__t"><input type="radio" name="payment" value="payonaccount" checked><span>Pay On Account <small>30 days credit</small></span></label>
            <div class="paym__body" data-pay-body>
{account}
            </div>
          </div>

          <!-- ============ ONCE FOR EVERY METHOD ============ -->
{shared(after)}
        </form>
      </div>

{summary()}
    </div>
  </div>
</main>
{FOOTER}"""


PAGES = [
    ("checkout-account-new-v4.html", "Checkout: Pay On Account, not approved yet", account_new, on_hold),
    ("checkout-account-approved-v4.html", "Checkout: Pay On Account, approved", account_approved, str),
]


def main():
    for name, title, account, after in PAGES:
        out = ROOT / name
        out.write_text(page(title, account(), after()), encoding="utf-8")
        print(f"wrote {name}  ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

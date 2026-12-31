#!/usr/bin/env python3
"""Generate the My credit account page (Pay On Account, 30 days credit).

    account-credit-v4.html

Uses the account shell from build.py: credit boxes laid out like Points and
rewards, then the orders table with the live My orders columns plus time and
credit used. Writes only this page, so the other account pages are untouched.

    python scripts/account/build_credit.py
"""

import build
from build import ROOT, esc, icon, shell

# Sample data. The orders add up to the spent credit, and what remains is the
# available credit shown at checkout (checkout-account-approved-v4.html).
TOTAL = 5000.00
SHIP_TO = "Mr Anjana Solanki"
ORDERS = [
    {"id": "000000741", "date": "28/12/2026", "time": "14:32", "total": 1245.60, "status": "Pending"},
    {"id": "000000740", "date": "15/12/2026", "time": "10:05", "total": 1078.90, "status": "Pending"},
    {"id": "000000739", "date": "07/12/2026", "time": "16:48", "total": 675.50, "status": "Pending"},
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


def credit_page():
    spent = sum(o["total"] for o in ORDERS)
    main = f"""          <div class="stats">
{box("Total credit", TOTAL, "Your approved credit limit", hero=True)}
{box("Spent credit", spent, "Used on your orders")}
{box("Remaining credit", TOTAL - spent, "Left to use at checkout")}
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
          </section>"""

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
        ("account-v4.css?v=6", "account-v4.css?v=9"),
    ]:
        assert html.count(old) == 1, old
        html = html.replace(old, new)
    return html


if __name__ == "__main__":
    out = ROOT / "account-credit-v4.html"
    out.write_text(credit_page(), encoding="utf-8")
    print(f"wrote {out.name}  ({out.stat().st_size:,} bytes)")

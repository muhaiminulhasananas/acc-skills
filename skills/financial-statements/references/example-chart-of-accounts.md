# ShopExample Chart of Accounts — Statement Mapping

How ShopExample's real records map onto the fixed statement templates. Use this
whenever the entity is ShopExample. Figures below are the ones already on record
for the user — they are context for mapping, not numbers to reuse in a new
period. Every new period's figures come from that period's source ledger.

## Business model (on record)

- Quick commerce from independent local shops within a user-selected 4–5 km
  radius; ordering from farther shops is possible but slower and costlier.
- Two delivery tiers: **quick** (nearby, fast, cheaper) vs **express**
  (farther, slower, higher fee).
- Priority categories in order: (1) fashion items, (2) medicine,
  (3) gadget accessories; everyday grocery / daily essentials as a starting
  category.
- Launch sequence: Phase 1 example-city–Lalmatia–Mohammadpur–Shyamoli–
  Farmgate/Kolabagan; Phase 2 Gulshan–Banani; Phase 3 east Dhaka;
  Phase 4 Mirpur/Uttara. (The business plan still names a different sequence
  — if a SME grant figure and the plan disagree, flag it; do not silently pick
  one. See the variance sub-skill.)

## Revenue mapping (income statement — product revenue)

| ShopExample record | Statement line |
|---|---|
| Fashion item sales | Product revenue — fashion |
| Medicine sales | Product revenue — medicine |
| Gadget accessory sales | Product revenue — gadget accessories |
| Grocery / daily essentials sales | Product revenue — grocery |
| Quick delivery fee charged to customer | Service revenue — quick delivery |
| Express delivery fee charged to customer | Service revenue — express delivery |
| Shop commission earned (if ShopExample takes a cut) | Service revenue — commission |

Keep the category split whenever the source data supports it — the mix
effect in variance analysis depends on it. If a period's records do not
split by category, the line shows `not provided`, not a guessed split.

## Cost mapping

| ShopExample record | Statement line |
|---|---|
| Rider payout per delivery | Cost of revenue — rider payout |
| Shop commission paid out (if ShopExample pays shops) | Cost of revenue — shop commission |
| Packaging, bags, fuel top-ups tied to an order | Cost of revenue — delivery supplies |
| Rider kit, city-lead pay, zone buffer spend | Operating expenses — G&A (or the matching line the source names) |
| App / platform running costs | Operating expenses — G&A |
| Marketing, launch promos | Operating expenses — Sales & marketing |

## Unit economics (on record, for the budget comparison)

- The SME grant / Claude model puts **contribution at Tk 49 per order on
  Tk 71 income** per order. Treat that as the budget baseline for
  contribution-per-order variance — and flag it if the plan and the form
  disagree on the figure for the period being reported.
- Track per period: orders delivered, average order value, delivery fee
  collected, rider payout per order, contribution per order, cash at period
  end. These feed the key-metrics summary in the variance phase.

## Balance-sheet notes for a pre-launch / early-stage ShopExample

- Cash in bKash / bank / cash-on-hand: all under cash and cash equivalents,
  split out in the notes so the cash tie-out can be checked per wallet.
- SME grant loan/grant, when received: liability (loan) or equity/grant per its
  terms — never assume; record the terms from the approval letter as a
  source row.
- Owner contributions (the user's own funds in): equity, not revenue. This is
  the most common tie-out break for a founder-funded startup — the
  reconcile phase checks it explicitly.

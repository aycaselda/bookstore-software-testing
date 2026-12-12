# Equivalence partitioning (Phase A)

Each input is split into classes in which the requirements demand the same
behaviour. One representative value per class is tested; boundaries between
classes are covered separately in the boundary value analysis.

Notation: `V` = valid class, `I` = invalid class. Requirement IDs refer to
`docs/requirements.md`.

## 1. Pricing inputs

### 1.1 Subtotal (cents)

| ID | Class | Type | Range | Representative | Expected behaviour | Req. |
| --- | --- | --- | --- | --- | --- | --- |
| EP-S1 | Negative | I | s < 0 | -500 | `ValueError` from `discount_rate` and `shipping_fee` | R-P1 |
| EP-S2 | Below discount threshold | V | 0 <= s < 10,000 | 5,000 | Premium rate 10%; shipping charged | R-P2, R-P3 |
| EP-S3 | Discount threshold reached, shipping charged | V | 10,000 <= s < 15,000 | 12,000 | Premium rate 15%; shipping charged | R-P2, R-P3 |
| EP-S4 | Free shipping | V | s >= 15,000 | 20,000 | Premium rate 15%; shipping 0 | R-P2, R-P3 |

Zero is part of EP-S2 (R-P1 states it is valid); it is tested explicitly as a
boundary value.

### 1.2 Discount flags (premium, coupon)

| ID | Class | premium | coupon | Expected rate | Req. |
| --- | --- | --- | --- | --- | --- |
| EP-D1 | Premium without coupon | True | False | 10% (s < 10,000) / 15% (s >= 10,000) | R-P2 |
| EP-D2 | Premium with coupon (no stacking) | True | True | Same as EP-D1; coupon ignored | R-P2 |
| EP-D3 | Non-premium with coupon | False | True | 5% | R-P2 |
| EP-D4 | Non-premium without coupon | False | False | 0% | R-P2 |

### 1.3 Shipping flags (premium, express), subtotal < 15,000

| ID | Class | premium | express | Expected fee | Req. |
| --- | --- | --- | --- | --- | --- |
| EP-H1 | Premium | True | any | 500 | R-P3 |
| EP-H2 | Non-premium express | False | True | 1,500 | R-P3 |
| EP-H3 | Non-premium standard | False | False | 1,000 | R-P3 |

For subtotal >= 15,000 (EP-S4) the fee is 0 for every flag combination.

### 1.4 Discount rounding

| ID | Class | Example | Expected | Req. |
| --- | --- | --- | --- | --- |
| EP-R1 | Discount is a whole number of cents | 5,000 x 5% = 250 | 250 | R-P4 |
| EP-R2 | Discount has a fractional part | 4,999 x 5% = 249.95 | 249 (rounded down) | R-P4 |

## 2. Order inputs (`Bookstore.place`)

Initial stock in the examples: `{'A': 5}`.

| ID | Input | Class | Type | Representative | Expected behaviour | Req. |
| --- | --- | --- | --- | --- | --- | --- |
| EP-O1 | order_id | New, unique ID | V | `'O1'` on empty store | Order stored | R-O1, R-O2 |
| EP-O2 | order_id | Duplicate ID | I | `'O1'` placed twice | `ValueError`; stock and orders unchanged | R-O1 |
| EP-O3 | sku | Existing SKU | V | `'A'` | Order accepted | R-O1 |
| EP-O4 | sku | Unknown SKU | I | `'Z'` | `ValueError`; unchanged | R-O1 |
| EP-O5 | quantity | Positive, within stock | V | 2 (stock 5) | Stock 5 -> 3 | R-O1, R-O2 |
| EP-O6 | quantity | Zero or negative | I | 0, -1 | `ValueError`; unchanged | R-O1 |
| EP-O7 | quantity | Greater than stock | I | 6 (stock 5) | `ValueError`; unchanged | R-O1 |
| EP-O8 | unit_price | Positive | V | 2,000 | Order accepted | R-O1 |
| EP-O9 | unit_price | Zero or negative | I | 0, -100 | `ValueError`; unchanged | R-O1 |
| EP-O10 | initial stock | Zero | V input / I order | `{'A': 0}`, quantity 1 | `ValueError` (insufficient stock) | R-O1 |

"Unchanged" means `shop.stock` and `shop.orders` are equal to their values
before the call.

## 3. Order identifiers for ship/cancel

| ID | Class | Type | Representative | Expected behaviour | Req. |
| --- | --- | --- | --- | --- | --- |
| EP-K1 | Known order ID | V | `'O1'` after placing it | Transition handled by state table | R-O3 |
| EP-K2 | Unknown order ID | I | `'NOPE'` | `KeyError` for `ship` and `cancel` | R-O4 |

Order status classes (PLACED, SHIPPED, CANCELLED) are covered by the
state-transition table.

## 4. Representative test cases

Valid classes are combined so that each is covered at least once; invalid
classes are tested one at a time with all other inputs valid. Expected values
are calculated from the requirements, not from the implementation.

### 4.1 Pricing (`order_total(subtotal, premium, coupon, express)`)

| Test | Subtotal | premium | coupon | express | Discount | Shipping | Expected total | Classes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-P1 | 5,000 | False | False | False | 0 | 1,000 | 6,000 | S2, D4, H3 |
| TC-P2 | 5,000 | False | True | True | 250 | 1,500 | 6,250 | S2, D3, H2, R1 |
| TC-P3 | 5,000 | True | True | False | 500 | 500 | 5,000 | S2, D2, H1 |
| TC-P4 | 12,000 | True | False | True | 1,800 | 500 | 10,700 | S3, D1, H1 |
| TC-P5 | 12,000 | False | True | False | 600 | 1,000 | 12,400 | S3, D3, H3 |
| TC-P6 | 20,000 | True | True | True | 3,000 | 0 | 17,000 | S4, D2 |
| TC-P7 | 20,000 | False | False | True | 0 | 0 | 20,000 | S4, D4 |
| TC-P8 | 4,999 | False | True | False | 249 | 1,000 | 5,750 | S2, D3, R2 |
| TC-P9 | -500 | False | False | False | - | - | `ValueError` | S1 |

### 4.2 Orders (store `{'A': 5}`)

| Test | Call | Expected | Classes |
| --- | --- | --- | --- |
| TC-O1 | `place('O1', 'A', 2, 2000)` | Returns 5,000 (subtotal 4,000, no discount, shipping 1,000); stock 3; status PLACED | O1, O3, O5, O8 |
| TC-O2 | `place('O1', ...)` twice | Second call `ValueError`; stock and orders as after the first call | O2 |
| TC-O3 | `place('O1', 'Z', 1, 100)` | `ValueError`; unchanged | O4 |
| TC-O4 | `place('O1', 'A', 0, 100)` | `ValueError`; unchanged | O6 |
| TC-O5 | `place('O1', 'A', 6, 100)` | `ValueError`; unchanged | O7 |
| TC-O6 | `place('O1', 'A', 1, 0)` | `ValueError`; unchanged | O9 |
| TC-O7 | store `{'A': 0}`, `place('O1', 'A', 1, 100)` | `ValueError`; unchanged | O10 |
| TC-O8 | `ship('NOPE')`, `cancel('NOPE')` | `KeyError` | K2 |

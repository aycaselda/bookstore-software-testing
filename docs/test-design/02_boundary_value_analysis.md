# Boundary value analysis (Phase A)

Boundaries are the points where the requirements change behaviour, i.e. the
edges of the equivalence classes in `01_equivalence_partitioning.md`. For each
boundary the last value of one class and the first value of the next class are
tested (two-value BVA). Inputs are integers, so the step is 1 cent or 1 unit.
Expected values are calculated from the requirements, not from the
implementation.

## 1. Subtotal boundaries

| Boundary | Source | Values tested |
| --- | --- | --- |
| Valid/invalid | R-P1: negative raises `ValueError`, zero is valid | -1, 0 |
| Premium discount 10% -> 15% | R-P2: "at least 10,000" | 9,999, 10,000 |
| Shipping charged -> free | R-P3: "at least 15,000" | 14,999, 15,000 |

### 1.1 Discount (`discount_rate`, `order_total`)

| ID | Subtotal | premium | coupon | Expected rate | Expected discount (cents) | Req. |
| --- | --- | --- | --- | --- | --- | --- |
| BVA-S1 | -1 | False | False | `ValueError` | - | R-P1 |
| BVA-S2 | 0 | True | False | 10% | 0 | R-P1, R-P2 |
| BVA-S3 | 9,999 | True | False | 10% | 999 (999.9 rounded down) | R-P2, R-P4 |
| BVA-S4 | 10,000 | True | False | 15% | 1,500 | R-P2 |
| BVA-S5 | 9,999 | False | True | 5% | 499 (499.95 rounded down) | R-P2, R-P4 |
| BVA-S6 | 10,000 | False | True | 5% (threshold applies to premium only) | 500 | R-P2 |

### 1.2 Shipping (`shipping_fee`)

| ID | Subtotal | premium | express | Expected fee | Req. |
| --- | --- | --- | --- | --- | --- |
| BVA-H1 | -1 | False | False | `ValueError` | R-P1 |
| BVA-H2 | 0 | False | False | 1,000 | R-P1, R-P3 |
| BVA-H3 | 14,999 | False | False | 1,000 | R-P3 |
| BVA-H4 | 15,000 | False | False | 0 | R-P3 |
| BVA-H5 | 14,999 | False | True | 1,500 | R-P3 |
| BVA-H6 | 15,000 | False | True | 0 | R-P3 |
| BVA-H7 | 14,999 | True | False | 500 | R-P3 |
| BVA-H8 | 15,000 | True | False | 0 | R-P3 |

### 1.3 Order total at the boundaries (`order_total`)

| ID | Subtotal | premium | coupon | express | Discount | Shipping | Expected total | Req. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BVA-T1 | 0 | False | False | False | 0 | 1,000 | 1,000 | R-P1, R-P4 |
| BVA-T2 | 9,999 | True | False | False | 999 | 500 | 9,500 | R-P4 |
| BVA-T3 | 10,000 | True | False | False | 1,500 | 500 | 9,000 | R-P4 |
| BVA-T4 | 14,999 | True | False | False | 2,249 | 500 | 13,250 | R-P4 |
| BVA-T5 | 15,000 | True | False | False | 2,250 | 0 | 12,750 | R-P4 |

BVA-T5 also checks that shipping eligibility uses the original subtotal: the
discounted amount (12,750) is below 15,000, but shipping must still be free.

## 2. Order boundaries (`Bookstore.place`)

Initial stock in all cases: `{'A': 5}`. "Unchanged" means `stock` and `orders`
equal their values before the call.

| Boundary | Source | Values tested |
| --- | --- | --- |
| Quantity invalid/valid | R-O1: quantity must be positive | 0, 1 |
| Quantity within/over stock | R-O1: exactly the available stock is allowed | 5, 6 |
| Unit price invalid/valid | R-O1: unit price must be positive | 0, 1 |

| ID | Call | Expected | Req. |
| --- | --- | --- | --- |
| BVA-Q1 | `place('O1', 'A', 0, 100)` | `ValueError`; unchanged | R-O1 |
| BVA-Q2 | `place('O1', 'A', 1, 100)` | Total 1,100 (100 + shipping 1,000); stock 4; PLACED | R-O1, R-O2 |
| BVA-Q3 | `place('O1', 'A', 5, 100)` | Total 1,500 (500 + shipping 1,000); stock 0; PLACED | R-O1, R-O2 |
| BVA-Q4 | `place('O1', 'A', 6, 100)` | `ValueError`; unchanged | R-O1 |
| BVA-U1 | `place('O1', 'A', 1, 0)` | `ValueError`; unchanged | R-O1 |
| BVA-U2 | `place('O1', 'A', 1, 1)` | Total 1,001 (1 + shipping 1,000); stock 4; PLACED | R-O1, R-O2 |

## 3. Boundaries covered

| Requirement | Boundary | Test IDs |
| --- | --- | --- |
| R-P1 | subtotal -1 / 0 | BVA-S1, BVA-S2, BVA-H1, BVA-H2, BVA-T1 |
| R-P2 | premium 9,999 / 10,000 | BVA-S3, BVA-S4, BVA-T2, BVA-T3 |
| R-P2 | threshold does not apply to coupon | BVA-S5, BVA-S6 |
| R-P3 | 14,999 / 15,000 for each fee class | BVA-H3 to BVA-H8, BVA-T4, BVA-T5 |
| R-P4 | rounding down, original subtotal for shipping | BVA-S3, BVA-S5, BVA-T5 |
| R-O1 | quantity 0 / 1 and 5 / 6, unit price 0 / 1 | BVA-Q1 to BVA-Q4, BVA-U1, BVA-U2 |

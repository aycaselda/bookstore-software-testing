# Decision tables (Phase A)

Discount and shipping are modelled separately. Each table uses the threshold
condition and two Boolean flags, as required by the brief. A negative subtotal
is handled by a separate rule (R0) because it raises `ValueError` before any
other condition matters (R-P1). `-` means "don't care": the action is the same
whatever the value of that condition.

## 1. Discount (`discount_rate`)

Conditions: C1 = subtotal >= 10,000; C2 = premium; C3 = coupon.
Precondition for rules 1-8: subtotal >= 0.

### 1.1 Complete table (2^3 = 8 rules)

| Condition / action | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 subtotal >= 10,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 coupon | T | F | T | F | T | F | T | F |
| **Discount rate** | 15% | 15% | 5% | 0% | 10% | 10% | 5% | 0% |
| Test subtotal | 12,000 | 12,000 | 12,000 | 12,000 | 5,000 | 5,000 | 5,000 | 5,000 |
| Test ID | DT-D1 | DT-D2 | DT-D3 | DT-D4 | DT-D5 | DT-D6 | DT-D7 | DT-D8 |

Separate rule R0: subtotal < 0 -> `ValueError` (C1-C3 don't care). Test DT-D0:
subtotal -1.

### 1.2 Reduced table

| Condition / action | RD1 | RD2 | RD3 | RD4 | R0 |
| --- | --- | --- | --- | --- | --- |
| subtotal < 0 | F | F | F | F | T |
| C1 subtotal >= 10,000 | T | F | - | - | - |
| C2 premium | T | T | F | F | - |
| C3 coupon | - | - | T | F | - |
| **Action** | 15% | 10% | 5% | 0% | `ValueError` |
| Merges | R1, R2 | R5, R6 | R3, R7 | R4, R8 | - |

Justification of the reductions:

- **RD1, RD2 (coupon = -):** R-P2 states that premium and coupon discounts do
  not stack. For a premium customer the coupon never changes the rate, so R1/R2
  and R5/R6 have identical actions and differ only in C3.
- **RD3, RD4 (threshold = -):** the 10,000 threshold applies only to premium
  customers. A non-premium customer gets 5% with a coupon and 0% without,
  regardless of the subtotal, so R3/R7 and R4/R8 differ only in C1.
- The reduced table has 4 rules (+ R0) instead of 8 and still covers every
  action. The complete table is kept for testing, because a defect could
  affect a combination that the reduction assumes to be equivalent (for
  example a coupon wrongly stacking with premium in R1).

## 2. Shipping (`shipping_fee`)

Conditions: C1 = subtotal >= 15,000; C2 = premium; C3 = express.
Precondition for rules 1-8: subtotal >= 0.

### 2.1 Complete table (8 rules)

| Condition / action | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 subtotal >= 15,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 express | T | F | T | F | T | F | T | F |
| **Shipping fee** | 0 | 0 | 0 | 0 | 500 | 500 | 1,500 | 1,000 |
| Test subtotal | 20,000 | 20,000 | 20,000 | 20,000 | 5,000 | 5,000 | 5,000 | 5,000 |
| Test ID | DT-H1 | DT-H2 | DT-H3 | DT-H4 | DT-H5 | DT-H6 | DT-H7 | DT-H8 |

Separate rule R0: subtotal < 0 -> `ValueError`. Test DT-H0: subtotal -1.

### 2.2 Reduced table

| Condition / action | RH1 | RH2 | RH3 | RH4 | R0 |
| --- | --- | --- | --- | --- | --- |
| subtotal < 0 | F | F | F | F | T |
| C1 subtotal >= 15,000 | T | F | F | F | - |
| C2 premium | - | T | F | F | - |
| C3 express | - | - | T | F | - |
| **Action** | 0 | 500 | 1,500 | 1,000 | `ValueError` |
| Merges | R1-R4 | R5, R6 | R7 | R8 | - |

Justification of the reductions:

- **RH1 (premium = -, express = -):** R-P3 makes shipping free for every
  customer at or above 15,000, so the four rules R1-R4 share one action.
- **RH2 (express = -):** below the threshold a premium customer pays 500;
  R-P3 gives the 1,500 express price only to non-premium customers, so R5 and
  R6 differ only in C3.
- R7 and R8 cannot be merged: express changes the fee (1,500 vs 1,000).
- The reduced table has 4 rules (+ R0) instead of 8.

## 3. Requirement mapping

| Table | Rules | Requirement |
| --- | --- | --- |
| Discount | R0 | R-P1 |
| Discount | R1-R8 | R-P2 |
| Shipping | R0 | R-P1 |
| Shipping | R1-R8 | R-P3 |

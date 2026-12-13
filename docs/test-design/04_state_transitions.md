# State-transition table (Phase A)

Order lifecycle from R-O2, R-O3 and R-O4. States: PLACED, SHIPPED, CANCELLED.
SHIPPED and CANCELLED are terminal. Events: `ship(order_id)`,
`cancel(order_id)`. In every test the store starts with stock `{'A': 5}` and
order `O1` is placed with quantity 2, so stock is 3 while `O1` is reserved.

## 1. State diagram (valid transitions)

```
              place (valid)
   (none) ----------------------> PLACED
                                  |    |
                     ship         |    |   cancel
                (stock unchanged) |    |   (stock +2, once)
                                  v    v
                             SHIPPED  CANCELLED
                             (terminal) (terminal)
```

## 2. Complete state-transition table

Every state is combined with every event, including invalid ones.

| ID | Current state | Event | Valid? | Expected next state | Expected stock of A | Expected result | Req. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ST-1 | PLACED | ship | Yes | SHIPPED | 3 (unchanged) | No error | R-O3 |
| ST-2 | PLACED | cancel | Yes | CANCELLED | 5 (restored) | No error | R-O3 |
| ST-3 | SHIPPED | ship | No | SHIPPED | 3 | `ValueError` | R-O4 |
| ST-4 | SHIPPED | cancel | No | SHIPPED | 3 | `ValueError` | R-O3, R-O4 |
| ST-5 | CANCELLED | ship | No | CANCELLED | 5 | `ValueError` | R-O3, R-O4 |
| ST-6 | CANCELLED | cancel | No | CANCELLED | 5 (not restored twice) | `ValueError` | R-O3, R-O4 |
| ST-7 | unknown ID | ship | No | - | 3 | `KeyError` | R-O4 |
| ST-8 | unknown ID | cancel | No | - | 3 | `KeyError` | R-O4 |

For invalid transitions (ST-3 to ST-8) both the order status and the stock
must be checked after the exception: R-O4 requires that they do not change.

## 3. Transition sequences

| ID | Sequence | Expected final state | Expected stock of A | Req. |
| --- | --- | --- | --- | --- |
| SEQ-1 | place -> ship -> cancel | SHIPPED (cancel raises `ValueError`) | 3 | R-O3, R-O4 |
| SEQ-2 | place -> cancel -> cancel | CANCELLED (second cancel raises `ValueError`) | 5 | R-O3 |
| SEQ-3 | place O1 (2) -> place O2 (3) -> cancel O1 | O1 CANCELLED, O2 PLACED | 2 | R-O2, R-O3 |

SEQ-3 checks that cancelling one order restores only its own quantity and
does not affect another order.

## 4. Coverage of the model

| Criterion | Covered by |
| --- | --- |
| Every state reached | PLACED (all), SHIPPED (ST-1), CANCELLED (ST-2) |
| Every valid transition | ST-1, ST-2 |
| Every invalid state/event pair | ST-3 to ST-6 |
| Unknown order ID | ST-7, ST-8 |

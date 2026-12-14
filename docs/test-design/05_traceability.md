# Traceability matrix

Generated from the test IDs and docstrings in `tests/`. Each test lists the
design rows it implements and the requirements it checks.

## Requirement -> number of tests

| Requirement | Tests |
| --- | --- |
| R-P1 | 6 |
| R-P2 | 14 |
| R-P3 | 16 |
| R-P4 | 14 |
| R-O1 | 12 |
| R-O2 | 5 |
| R-O3 | 3 |
| R-O4 | 10 |

## Test -> design rows and requirements

| Test | Design rows | Requirements |
| --- | --- | --- |
| `tests/test_orders.py::test_valid_order_is_stored` | EP-O1/O3/O5/O8, TC-O1 | R-O1, R-O2 |
| `tests/test_orders.py::test_valid_order_boundaries[BVA-Q2 R-O1]` | BVA-Q2 | R-O1 |
| `tests/test_orders.py::test_valid_order_boundaries[BVA-Q3 R-O1]` | BVA-Q3 | R-O1 |
| `tests/test_orders.py::test_valid_order_boundaries[BVA-U2 R-O1]` | BVA-U2 | R-O1 |
| `tests/test_orders.py::test_order_total_uses_pricing_rules` |  | R-O2, R-P2 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[EP-O4 unknown SKU R-O1]` | EP-O4 | R-O1 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[BVA-Q1 quantity 0 R-O1]` | BVA-Q1 | R-O1 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[EP-O6 quantity -1 R-O1]` | EP-O6 | R-O1 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[BVA-Q4 quantity over stock R-O1]` | BVA-Q4 | R-O1 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[BVA-U1 price 0 R-O1]` | BVA-U1 | R-O1 |
| `tests/test_orders.py::test_invalid_order_rejected_without_side_effects[EP-O9 price -100 R-O1]` | EP-O9 | R-O1 |
| `tests/test_orders.py::test_duplicate_order_id_rejected` | EP-O2, TC-O2 | R-O1 |
| `tests/test_orders.py::test_order_with_zero_stock_rejected` | EP-O10, TC-O7 | R-O1 |
| `tests/test_orders.py::test_store_copies_initial_stock` |  | R-O2 |
| `tests/test_orders.py::test_ship_placed_order` | ST-1 | R-O3 |
| `tests/test_orders.py::test_cancel_placed_order` | ST-2 | R-O3 |
| `tests/test_orders.py::test_invalid_transition_rejected_without_side_effects[ST-3 SHIPPED ship R-O4]` | ST-3 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_rejected_without_side_effects[ST-4 SHIPPED cancel R-O4]` | ST-4 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_rejected_without_side_effects[ST-5 CANCELLED ship R-O4]` | ST-5 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_rejected_without_side_effects[ST-6 CANCELLED cancel R-O4]` | ST-6 | R-O4 |
| `tests/test_orders.py::test_unknown_order_id_raises_key_error[ST-7 R-O4]` | EP-K2, ST-7, TC-O8 | R-O4 |
| `tests/test_orders.py::test_unknown_order_id_raises_key_error[ST-8 R-O4]` | EP-K2, ST-8, TC-O8 | R-O4 |
| `tests/test_orders.py::test_cancel_restores_only_its_own_quantity` | SEQ-3 | R-O2, R-O3 |
| `tests/test_orders.py::test_invalid_transition_reports_transition_error[ST-3 msg]` | ST-3 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_reports_transition_error[ST-4 msg]` | ST-4 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_reports_transition_error[ST-5 msg]` | ST-5 | R-O4 |
| `tests/test_orders.py::test_invalid_transition_reports_transition_error[ST-6 msg]` | ST-6 | R-O4 |
| `tests/test_pricing.py::test_discount_rate_rejects_negative_subtotal[BVA-S1 R-P1]` | BVA-S1 | R-P1 |
| `tests/test_pricing.py::test_discount_rate_rejects_negative_subtotal[EP-S1 R-P1]` | EP-S1 | R-P1 |
| `tests/test_pricing.py::test_shipping_fee_rejects_negative_subtotal[BVA-H1 R-P1]` | BVA-H1 | R-P1 |
| `tests/test_pricing.py::test_shipping_fee_rejects_negative_subtotal[EP-S1 R-P1]` | EP-S1 | R-P1 |
| `tests/test_pricing.py::test_order_total_rejects_negative_subtotal` | TC-P9 | R-P1 |
| `tests/test_pricing.py::test_zero_subtotal_is_valid` | BVA-H2, BVA-S2, BVA-T1 | R-P1 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D1 R-P2]` | DT-D1 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D2 R-P2]` | DT-D2 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D3 R-P2]` | DT-D3 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D4 R-P2]` | DT-D4 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D5 R-P2]` | DT-D5 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D6 R-P2]` | DT-D6 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D7 R-P2]` | DT-D7 | R-P2 |
| `tests/test_pricing.py::test_discount_decision_table[DT-D8 R-P2]` | DT-D8 | R-P2 |
| `tests/test_pricing.py::test_discount_boundaries[BVA-S2 R-P2]` | BVA-S2 | R-P2 |
| `tests/test_pricing.py::test_discount_boundaries[BVA-S3 R-P2]` | BVA-S3 | R-P2 |
| `tests/test_pricing.py::test_discount_boundaries[BVA-S4 R-P2]` | BVA-S4 | R-P2 |
| `tests/test_pricing.py::test_discount_boundaries[BVA-S5 R-P2]` | BVA-S5 | R-P2 |
| `tests/test_pricing.py::test_discount_boundaries[BVA-S6 R-P2]` | BVA-S6 | R-P2 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H1 R-P3]` | DT-H1 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H2 R-P3]` | DT-H2 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H3 R-P3]` | DT-H3 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H4 R-P3]` | DT-H4 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H5 R-P3]` | DT-H5 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H6 R-P3]` | DT-H6 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H7 R-P3]` | DT-H7 | R-P3 |
| `tests/test_pricing.py::test_shipping_decision_table[DT-H8 R-P3]` | DT-H8 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H2 R-P3]` | BVA-H2 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H3 R-P3]` | BVA-H3 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H4 R-P3]` | BVA-H4 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H5 R-P3]` | BVA-H5 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H6 R-P3]` | BVA-H6 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H7 R-P3]` | BVA-H7 | R-P3 |
| `tests/test_pricing.py::test_shipping_boundaries[BVA-H8 R-P3]` | BVA-H8 | R-P3 |
| `tests/test_pricing.py::test_order_total[TC-P1 R-P4]` | TC-P1 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P2 R-P4]` | TC-P2 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P3 R-P4]` | TC-P3 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P4 R-P4]` | TC-P4 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P5 R-P4]` | TC-P5 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P6 R-P4]` | TC-P6 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P7 R-P4]` | TC-P7 | R-P4 |
| `tests/test_pricing.py::test_order_total[TC-P8 R-P4]` | TC-P8 | R-P4 |
| `tests/test_pricing.py::test_order_total[BVA-T2 R-P4]` | BVA-T2 | R-P4 |
| `tests/test_pricing.py::test_order_total[BVA-T3 R-P4]` | BVA-T3 | R-P4 |
| `tests/test_pricing.py::test_order_total[BVA-T4 R-P4]` | BVA-T4 | R-P4 |
| `tests/test_pricing.py::test_order_total[BVA-T5 R-P4]` | BVA-T5 | R-P4 |
| `tests/test_pricing.py::test_discount_is_rounded_down` | EP-R2 | R-P4 |
| `tests/test_pricing.py::test_shipping_uses_original_subtotal` | BVA-T5 | R-P4 |
| `tests/test_starter.py::test_standard_shipping` | starter | R-P3 |
| `tests/test_starter.py::test_order_reduces_stock` | starter | R-O2 |

# Requirement IDs

Short IDs for the authoritative functional requirements in the project brief
(section 4). Tests and design tables refer to these IDs. Monetary values are
integer cents.

## Pricing

| ID | Requirement |
| --- | --- |
| R-P1 | A negative subtotal raises `ValueError`; zero is a valid subtotal. |
| R-P2 | Premium: 15% discount if subtotal >= 10,000, otherwise 10%. Non-premium: 5% with coupon, otherwise 0%. Premium and coupon do not stack. |
| R-P3 | Shipping is free if subtotal >= 15,000. Below that: premium 500, non-premium express 1,500, otherwise 1,000. |
| R-P4 | Total = subtotal - discount + shipping. Discount is rounded down to whole cents. Shipping eligibility uses the original subtotal. |

## Inventory and order lifecycle

| ID | Requirement |
| --- | --- |
| R-O1 | A new order needs a unique order ID, an existing SKU, quantity > 0, unit price > 0 and sufficient stock (ordering exactly the available stock is allowed). Otherwise `ValueError`, and stock and orders are unchanged. |
| R-O2 | A successful order decreases stock by its quantity, stores its calculated total and has status PLACED. |
| R-O3 | Only PLACED orders can be shipped or cancelled. Ship -> SHIPPED, stock unchanged. Cancel -> CANCELLED, reserved stock restored exactly once. |
| R-O4 | SHIPPED and CANCELLED are terminal. Invalid transitions raise `ValueError` and change neither state nor stock. Unknown order ID on ship/cancel raises `KeyError`. |

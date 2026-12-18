REFUND = "Customers can request a refund within 30 days of purchase."
POLICY = REFUND + " Refunds are processed within 5–7 business days after approval."

CASES = [
    (POLICY, REFUND),
    (REFUND, "Customers can request a refund within 60 days of purchase."),
    (POLICY, "Customers can request a refund within 30 days, and refunds are "
             "guaranteed to be processed within 24 hours."),
]

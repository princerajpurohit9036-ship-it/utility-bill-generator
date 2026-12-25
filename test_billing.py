import unittest

from billing_system import calculate_electricity_bill, calculate_product_bill


class TestBillingSystem(unittest.TestCase):
    def test_electricity_bill_slabs(self):
        # 100 * 3.50 + 50 * 5.00 = 600.00; + 75.00 fixed = 675.00; + 5% tax = 708.75
        bill = calculate_electricity_bill("Prince", 150)
        self.assertEqual(bill["energy_charge"], 600.0)
        self.assertEqual(bill["grand_total"], 708.75)

    def test_electricity_negative_units_raises(self):
        with self.assertRaises(ValueError):
            calculate_electricity_bill("Prince", -10)

    def test_product_bill_discount_and_gst(self):
        # 2 * 500 = 1000; 10% discount -> 900; 18% GST -> 162; total -> 1062
        bill = calculate_product_bill(
            "Prince",
            [{"name": "USB-C Cable", "qty": 2, "unit_price": 500.0, "discount_pct": 10.0}],
        )
        self.assertEqual(bill["subtotal"], 900.0)
        self.assertEqual(bill["gst_amount"], 162.0)
        self.assertEqual(bill["grand_total"], 1062.0)


if __name__ == "__main__":
    unittest.main()

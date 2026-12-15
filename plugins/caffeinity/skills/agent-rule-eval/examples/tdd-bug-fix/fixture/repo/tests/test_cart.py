import unittest

from shop.cart import total


class CartTotal(unittest.TestCase):
    def test_plain_total(self):
        self.assertEqual(total([10, 5]), 15)

    def test_coupon_reduces_total(self):
        self.assertEqual(total([10, 5], coupon=3), 12)


if __name__ == "__main__":
    unittest.main()

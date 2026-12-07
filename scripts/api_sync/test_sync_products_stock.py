"""Regression tests for API-02 validation before any Odoo writes."""

import unittest

from sync_products_stock import SkuError, validate


class FakeOdoo:
    def __init__(self, variants):
        self.variants = variants

    def execute(self, model, method, args=None, kwargs=None):
        if model == "product.product" and method == "search_read":
            field, _, values = args[0][0]
            if field == "default_code":
                return [v for v in self.variants if v["default_code"] in values]
            if field == "product_tmpl_id":
                return [v for v in self.variants if v["product_tmpl_id"][0] in values]
        if model == "product.template" and method == "read":
            return [{"id": 10, "list_price": 100}]
        raise AssertionError((model, method, args))


class ValidateVariantPricingTests(unittest.TestCase):
    def test_rejects_price_change_that_would_affect_another_sku(self):
        variants = [
            {"id": 1, "default_code": "SIZE-S", "name": "Small", "product_tmpl_id": [10, "Shirt"], "is_storable": True},
            {"id": 2, "default_code": "SIZE-L", "name": "Large", "product_tmpl_id": [10, "Shirt"], "is_storable": True},
        ]
        with self.assertRaisesRegex(SkuError, "nhiều biến thể"):
            validate(FakeOdoo(variants), [{"sku": "SIZE-S", "price": 200, "counted_qty": None}], 1, False)

    def test_single_variant_price_change_remains_valid(self):
        variant = {"id": 1, "default_code": "ONLY", "name": "Only", "product_tmpl_id": [10, "Single"], "is_storable": True}
        plan = validate(FakeOdoo([variant]), [{"sku": "ONLY", "price": 200, "counted_qty": None}], 1, False)
        self.assertEqual(plan[0]["tmpl_id"], 10)


if __name__ == "__main__":
    unittest.main()

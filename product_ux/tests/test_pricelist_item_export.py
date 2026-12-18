##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPricelistItemExport(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.template = cls.env.ref("product_ux.export_pricelist_item_price_update")
        cls.pricelist = cls.env["product.pricelist"].create({"name": "Bulk update"})
        cls.product = cls.env["product.template"].create({"name": "Bulk Product", "default_code": "BULK-01"})
        cls.variant = cls.env["product.template"].create({"name": "Bulk Variant"}).product_variant_id
        cls.items = cls.env["product.pricelist.item"].create(
            [
                {
                    "pricelist_id": cls.pricelist.id,
                    "applied_on": "1_product",
                    "product_tmpl_id": cls.product.id,
                    "compute_price": "fixed",
                    "fixed_price": 10,
                    "date_start": "2026-01-01 03:00:00",
                },
                {
                    "pricelist_id": cls.pricelist.id,
                    "applied_on": "0_product_variant",
                    "product_id": cls.variant.id,
                    "compute_price": "percentage",
                    "percent_price": 5,
                    "min_quantity": 3,
                },
                {
                    "pricelist_id": cls.pricelist.id,
                    "applied_on": "3_global",
                    "compute_price": "percentage",
                    "percent_price": 2,
                },
                {
                    "pricelist_id": cls.pricelist.id,
                    "applied_on": "1_product",
                    "product_tmpl_id": cls.product.id,
                    "compute_price": "formula",
                    "price_discount": 15,
                    "min_quantity": 10,
                },
            ]
        )

    def test_template(self):
        self.assertTrue(self.template.import_compat)
        self.assertEqual(
            self.template.export_fields.mapped("name"),
            [
                "applied_description",
                "min_quantity",
                "compute_price",
                "fixed_price",
                "percent_price",
                "price_discount",
                "date_start",
                "date_end",
            ],
        )

    def test_export_import_updates_same_rules(self):
        """The exported file is imported back on the same rules, without new ones."""
        # a product with the same name must not take the rule on import
        self.env["product.template"].create({"name": "Bulk Product"})
        # the export dialog puts the external ID first on import-compatible exports
        fields = ["id", *self.template.export_fields.mapped("name")]
        rows = self.items.with_context(import_compat=True).export_data(fields)["datas"]
        description = fields.index("applied_description")
        self.assertEqual(
            [row[description] for row in rows],
            ["[BULK-01] Bulk Product", "Bulk Variant", "", "[BULK-01] Bulk Product"],
        )
        rows[0][fields.index("fixed_price")] = 123.45
        rows[1][fields.index("compute_price")] = rows[0][fields.index("compute_price")]
        rows[1][fields.index("fixed_price")] = 50
        rows[2][fields.index("percent_price")] = 7.5
        # a formula rule keeps its discount in price_discount, not in percent_price
        rows[3][fields.index("price_discount")] = 30

        # the import skips the columns it cannot write, as the description
        Item = self.env["product.pricelist.item"]
        importable = Item.fields_get(attributes=["readonly"])
        keep = [i for i, name in enumerate(fields) if name == "id" or not importable[name]["readonly"]]
        self.assertNotIn(description, keep)
        fields = [fields[i] for i in keep]
        rows = [[str(row[i]) if row[i] is not False else "" for i in keep] for row in rows]

        dry_run = Item.with_context(import_dryrun=True).load(fields, rows)
        self.assertFalse(dry_run["messages"])
        result = Item.load(fields, rows)

        self.assertFalse(result["messages"])
        self.assertEqual(result["ids"], self.items.ids)
        self.assertEqual(Item.search_count([("pricelist_id", "=", self.pricelist.id)]), 4)
        first, second, third, fourth = self.items
        self.assertEqual(first.fixed_price, 123.45)
        self.assertEqual(first.product_tmpl_id, self.product)
        self.assertEqual(str(first.date_start), "2026-01-01 03:00:00")
        self.assertEqual((second.compute_price, second.fixed_price), ("fixed", 50))
        self.assertEqual((second.applied_on, second.product_id), ("0_product_variant", self.variant))
        self.assertEqual(second.min_quantity, 3)
        self.assertEqual(third.percent_price, 7.5)
        self.assertEqual(third.applied_on, "3_global")
        self.assertEqual((fourth.compute_price, fourth.price_discount), ("formula", 30))

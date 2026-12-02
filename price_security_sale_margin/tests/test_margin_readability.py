from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestMarginReadability(TransactionCase):
    """The margin gives the cost away by subtraction, so it goes with it"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.restricted_user = new_test_user(
            cls.env,
            login="price_security_margin_reader",
            groups="base.group_user,sales_team.group_sale_salesman_all_leads,"
            "price_security.group_only_view_sale_price",
        )
        product = cls.env["product.product"].create(
            {"name": "Margin product", "list_price": 150.0, "standard_price": 100.0}
        )
        cls.order = cls.env["sale.order"].create(
            {
                "partner_id": cls.env["res.partner"].create({"name": "Margin customer"}).id,
                "order_line": [(0, 0, {"product_id": product.id, "product_uom_qty": 1})],
            }
        )

    def test_reading_the_margin_returns_nothing(self):
        line = self.order.order_line.with_user(self.restricted_user)
        self.assertFalse(line.read(["margin"])[0]["margin"])
        self.assertFalse(self.order.with_user(self.restricted_user).read(["margin"])[0]["margin"])

    def test_grouping_by_the_margin_is_denied(self):
        """The group key is the value itself"""
        with self.assertRaises(AccessError):
            self.env["sale.order.line"].with_user(self.restricted_user)._read_group([], ["margin"], ["__count"])

    def test_the_grouped_list_opens(self):
        """The grouped list asks for the total of every numeric field it loaded,
        and the hidden margin columns are loaded all the same, so `margin:sum`
        arrives with the rest: refusing it broke the list for the very user this
        protects"""
        groups = (
            self.env["sale.order.line"]
            .with_user(self.restricted_user)
            .formatted_read_group(
                [("order_id", "=", self.order.id)],
                ["order_id"],
                ["__count", "price_subtotal:sum", "margin:sum", "purchase_price:sum"],
            )
        )
        self.assertEqual(groups[0]["__count"], 1)
        self.assertEqual(groups[0]["price_subtotal:sum"], 150.0)
        self.assertFalse(groups[0]["margin:sum"])
        self.assertFalse(groups[0]["purchase_price:sum"])

    def test_the_margin_is_still_computed(self):
        """The ORM reads it back while creating the line, so it cannot be denied there"""
        self.assertEqual(self.order.order_line.margin, 50.0)

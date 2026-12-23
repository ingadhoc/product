from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestCostReadability(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.restricted_user = new_test_user(
            cls.env,
            login="price_security_cost_reader",
            groups="base.group_user,sales_team.group_sale_salesman_all_leads,"
            "stock.group_stock_user,price_security.group_only_view_sale_price",
        )
        cls.product = cls.env["product.product"].create(
            {
                "name": "Restricted cost product",
                "is_storable": True,
                "list_price": 150.0,
                "standard_price": 100.0,
            }
        )

    def _as_user(self, model):
        return self.env[model].with_user(self.restricted_user)

    def test_reading_the_cost_returns_nothing(self):
        """read and search_read: the path the AI agent and the API use"""
        product = self._as_user("product.product")
        self.assertFalse(product.browse(self.product.id).read(["standard_price"])[0]["standard_price"])
        self.assertFalse(product.search_read([("id", "=", self.product.id)], ["standard_price"])[0]["standard_price"])

    def test_searching_by_the_cost_is_denied(self):
        with self.assertRaises(AccessError):
            self._as_user("product.product").search_count([("standard_price", ">", 0)])

    def test_ordering_by_the_cost_is_denied(self):
        with self.assertRaises(AccessError):
            self._as_user("product.product").search([], order="standard_price desc")

    def test_grouping_by_the_cost_is_denied(self):
        """The group key is the value itself"""
        with self.assertRaises(AccessError):
            self._as_user("product.product")._read_group([], ["standard_price"], ["__count"])

    def test_totalling_the_cost_comes_back_empty(self):
        """The grouped list asks for the total of the columns it hid, so it comes back empty"""
        rows = self._as_user("product.product")._read_group(
            [("id", "=", self.product.id)], [], ["list_price:sum", "standard_price:sum"]
        )
        self.assertEqual(rows[0][0], 150.0)
        self.assertFalse(rows[0][1])

    def test_grouping_sets_by_the_cost_is_denied(self):
        """The pivot asks for several groupby at once, out of reach of `_read_group`"""
        with self.assertRaises(AccessError):
            self._as_user("product.product").formatted_read_grouping_sets([], [["standard_price"], []], ["__count"])

    def test_totalling_the_cost_on_the_pivot_comes_back_empty(self):
        rows = self._as_user("product.product").formatted_read_grouping_sets(
            [("id", "=", self.product.id)], [[], ["categ_id"]], ["list_price:sum", "standard_price:sum"]
        )
        for groups in rows:
            self.assertEqual(groups[0]["list_price:sum"], 150.0)
            self.assertFalse(groups[0]["standard_price:sum"])

    def test_having_on_an_aggregate_of_the_cost_is_denied(self):
        """The aggregate suffix is not part of the field name, and `having` gives
        the exact cost back in a handful of queries"""
        with self.assertRaises(AccessError):
            self._as_user("product.product")._read_group([], [], ["__count"], having=[("standard_price:sum", ">", 0)])

    def test_exporting_the_cost_is_denied(self):
        with self.assertRaises(AccessError):
            self._as_user("product.product").browse(self.product.id).export_data(["standard_price"])

    def test_exporting_the_cost_through_a_relation_is_denied(self):
        template = self._as_user("product.template").browse(self.product.product_tmpl_id.id)
        with self.assertRaises(AccessError):
            template.export_data(["product_variant_ids/standard_price"])

    def test_searching_by_the_cost_through_a_relation_is_denied(self):
        with self.assertRaises(AccessError):
            self._as_user("product.template").search_count([("product_variant_ids.standard_price", ">", 0)])

    def test_searching_by_the_cost_through_any_is_denied(self):
        """`any` is the same query as the dotted path, so it cannot be the way around it"""
        with self.assertRaises(AccessError):
            self._as_user("product.template").search_count(
                [("product_variant_ids", "any", [("standard_price", ">", 0)])]
            )

    def test_the_sale_price_is_still_readable(self):
        values = self._as_user("product.product").browse(self.product.id).read(["list_price"])
        self.assertEqual(values[0]["list_price"], 150.0)

    def test_the_server_still_reads_the_cost(self):
        """What breaks with `groups=`: the valuation reads the cost with the user"""
        self.assertEqual(self.product.with_user(self.restricted_user).standard_price, 100.0)

    def test_an_unrestricted_user_still_reads_the_cost(self):
        values = self.env["product.product"].browse(self.product.id).read(["standard_price"])
        self.assertEqual(values[0]["standard_price"], 100.0)

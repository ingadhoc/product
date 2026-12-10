from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSaleMargin(TransactionCase):
    def _create_order(self, product_vals):
        product = self.env["product.product"].create({"name": "Product", "standard_price": 50.0, **product_vals})
        if "is_storable" in product._fields:
            product.is_storable = True
        if "property_cost_method" in product.categ_id._fields:
            # sale_stock_margin only recomputes the cost on non-standard cost methods
            product.categ_id = self.env["product.category"].create({"name": "AVCO", "property_cost_method": "average"})
        vals = {
            "partner_id": self.env["res.partner"].create({"name": "Customer"}).id,
            "order_line": [(0, 0, {"product_id": product.id, "product_uom_qty": 2.0, "price_unit": 200.0})],
        }
        if "ignore_exception" in self.env["sale.order"]._fields:
            # Sale exception rules of other modules (unapproved partner, credit limit) would stop the confirmation
            vals["ignore_exception"] = True
        return self.env["sale.order"].create(vals)

    def _confirm(self, orders):
        orders.action_confirm()
        self.assertEqual(set(orders.mapped("state")), {"sale"})

    def _deliver(self, order):
        picking = order.picking_ids
        picking.move_ids.quantity = 2.0
        picking.move_ids.picked = True
        picking.button_validate()

    def test_replenishment_cost_is_kept_after_confirm_and_delivery(self):
        order = self._create_order(
            {
                "replenishment_base_cost": 100.0,
                "replenishment_base_cost_currency_id": self.env.company.currency_id.id,
            }
        )
        line = order.order_line
        self.assertEqual(line.purchase_price, 100.0)

        self._confirm(order)
        self.assertEqual(line.purchase_price, 100.0)

        if order._fields.get("picking_ids"):
            self._deliver(order)
            self.assertEqual(line.purchase_price, 100.0)
        self.assertEqual(line.margin, 200.0)

    def test_only_confirmed_lines_with_replenishment_cost_are_kept(self):
        order = self._create_order(
            {
                "replenishment_base_cost": 100.0,
                "replenishment_base_cost_currency_id": self.env.company.currency_id.id,
            }
        )
        other = self._create_order({})
        self._confirm(order | other)
        order.order_line.product_id.replenishment_base_cost = 150.0
        other.order_line.product_id.standard_price = 80.0

        lines = order.order_line | other.order_line
        lines._compute_purchase_price_replenishment()
        self.assertEqual(order.order_line.purchase_price, 100.0)
        self.assertEqual(other.order_line.purchase_price, 80.0, "Without replenishment cost, the standard cost")

    def test_new_product_on_confirmed_line_takes_its_cost(self):
        currency = self.env.company.currency_id
        order = self._create_order(
            {"replenishment_base_cost": 100.0, "replenishment_base_cost_currency_id": currency.id}
        )
        self._confirm(order)
        line = order.order_line
        other = self.env["product.product"].create(
            {"name": "Other", "replenishment_base_cost": 300.0, "replenishment_base_cost_currency_id": currency.id}
        )

        # In the form: the line is a new record whose origin has the previous product
        edited = line.new({"product_id": other.id}, origin=line)
        edited._compute_purchase_price_replenishment()
        self.assertEqual(edited.purchase_price, 300.0)

        # Outside the form (code, import, RPC); with stock moves Odoo does not let the product change
        if line.product_updatable:
            line.product_id = other
            self.assertEqual(line.purchase_price, 300.0)

    def test_same_product_written_again_keeps_the_cost(self):
        order = self._create_order(
            {
                "replenishment_base_cost": 100.0,
                "replenishment_base_cost_currency_id": self.env.company.currency_id.id,
            }
        )
        self._confirm(order)
        line = order.order_line
        line.product_id.replenishment_base_cost = 150.0
        # e.g. an import that writes the same values again
        line.write({"product_id": line.product_id.id, "product_uom_id": line.product_uom_id.id})
        self.assertEqual(line.purchase_price, 100.0)

    def test_cost_keeps_the_standard_triggers(self):
        line_model = self.env["sale.order.line"]
        depends = self.registry.field_depends[line_model._fields["purchase_price"]]
        for path in ("product_id", "product_uom_id", "currency_id"):
            self.assertIn(path, depends)
        if "move_ids" in line_model._fields:
            self.assertIn("move_ids.value", depends)

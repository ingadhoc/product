from odoo import api, fields, models


def _purchase_price_depends(model):
    # Same triggers as every _compute_purchase_price override (stock moves, timesheets, expenses...)
    depends = []
    for cls in type(model).__mro__:
        deps = getattr(cls.__dict__.get("_compute_purchase_price"), "_depends", ())
        depends.extend(deps(model) if callable(deps) else deps)
    return depends


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # Own compute so sale_stock_margin, which loads above this module, cannot overwrite the replenishment cost
    purchase_price = fields.Float(compute="_compute_purchase_price_replenishment")

    @api.depends(_purchase_price_depends)
    def _compute_purchase_price_replenishment(self):
        # In the form, a confirmed line with a new product or unit needs the cost of the new one
        changed = self.filtered(
            lambda l: l.state == "sale"
            and l._origin
            and (l.product_id != l._origin.product_id or l.product_uom_id != l._origin.product_uom_id)
        )
        # Confirmed lines keep their replenishment cost; the rest follow the standard computation
        kept = (
            self.filtered(lambda l: l.state == "sale" and l.purchase_price and l.product_id.replenishment_cost)
            - changed
        )
        # Replenishment cost is applied inside the chain, so overrides above this module keep the last word
        (self - kept)._compute_purchase_price()
        # sale_stock_margin answers itself for lines with valued moves, without reaching the chain below
        changed._set_replenishment_cost()

    def write(self, vals):
        changed = self.browse()
        if "purchase_price" not in vals:
            changed = self.filtered(
                lambda l: l.state == "sale"
                and (
                    ("product_id" in vals and l.product_id.id != vals["product_id"])
                    or ("product_uom_id" in vals and l.product_uom_id.id != vals["product_uom_id"])
                )
            )
        res = super().write(vals)
        # Outside the form there is no _origin: take the cost of the new product or unit here
        changed._set_replenishment_cost()
        return res

    def _compute_purchase_price(self):
        super()._compute_purchase_price()
<<<<<<< 62e2a2e4481651eeb428f129cc105f24cba4e8d5
        # since 20.0 core leaves no cost on delivery, down payment and discount lines
        for line in self.filtered(lambda line: line.product_id and line._is_product_line()):
            order_id = line.order_id
            product_id = line.product_id
            product_uom_id = line.product_uom_id
            if product_id.replenishment_cost:
                frm_cur = product_id.currency_id
                to_cur = order_id.currency_id
                purchase_price = product_id.replenishment_cost
                if product_uom_id != product_id.uom_id:
                    purchase_price = product_id.uom_id._compute_price(purchase_price, product_uom_id)
                line.purchase_price = frm_cur._convert(
                    purchase_price,
                    to_cur,
                    order_id.company_id or self.env.company,
                    order_id.date_order or fields.Date.today(),
                    round=False,
                )
||||||| d8345e2517c68d0437d1891f3cbcd68ce60cc73f
        for line in self.filtered("product_id"):
            order_id = line.order_id
            product_id = line.product_id
            product_uom_id = line.product_uom_id
            if product_id.replenishment_cost:
                frm_cur = product_id.currency_id
                to_cur = order_id.currency_id
                purchase_price = product_id.replenishment_cost
                if product_uom_id != product_id.uom_id:
                    purchase_price = product_id.uom_id._compute_price(purchase_price, product_uom_id)
                line.purchase_price = frm_cur._convert(
                    purchase_price,
                    to_cur,
                    order_id.company_id or self.env.company,
                    order_id.date_order or fields.Date.today(),
                    round=False,
                )

    def _convert_price(self, product_cost, from_uom):
        if not product_cost:
            if not self.purchase_price:
                return product_cost
        if self.product_id.replenishment_cost:
            frm_cur = self.product_id.currency_id
            to_cur = self.currency_id or self.order_id.currency_id
            purchase_price = self.product_id.replenishment_cost
            if self.product_uom_id != from_uom:
                purchase_price = from_uom._compute_price(purchase_price, self.product_uom_id)
            return frm_cur._convert(
                purchase_price,
                to_cur,
                self.order_id.company_id or self.env.company,
                self.order_id.date_order or fields.Date.today(),
                round=False,
            )
        else:
            return super()._convert_price(product_cost, from_uom)
=======
        self._set_replenishment_cost()

    def _set_replenishment_cost(self):
        for line in self.filtered("product_id.replenishment_cost"):
            product = line.product_id
            cost = product.uom_id._compute_price(product.replenishment_cost, line.product_uom_id)
            line.purchase_price = product.currency_id._convert(
                cost,
                line.order_id.currency_id,
                line.order_id.company_id or self.env.company,
                line.order_id.date_order or fields.Date.today(),
                round=False,
            )
>>>>>>> d074f37726d32f262f1cc09f84c572f2654cab7f

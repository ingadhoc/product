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
        # Confirmed lines keep their replenishment cost; the rest follow the standard computation
        kept = self.filtered(lambda l: l.state == "sale" and l.purchase_price and l.product_id.replenishment_cost)
        # Replenishment cost is applied inside the chain, so overrides above this module keep the last word
        (self - kept)._compute_purchase_price()

    def _compute_purchase_price(self):
        super()._compute_purchase_price()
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

from odoo import api, models
from odoo.tools import float_compare


class ProductPricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    @api.onchange("compute_price")
    def _onchange_compute_price(self):
        """Surcharge rules round by default to the price precision, unless a
        rounding was already set. Discount rules are left as in Odoo: a rounded
        discount is no longer a plain discount, and sales stop showing it. So the
        default rounding is dropped when a surcharge is turned into a discount."""
        super()._onchange_compute_price()
        if self.compute_price not in ("markup", "discount"):
            return
        digits = self.env["decimal.precision"].sudo().precision_get("Product Price")
        rounding = 10**-digits
        if self.compute_price == "markup" and not self.price_round:
            self.price_round = rounding
        elif (
            self.compute_price == "discount" and float_compare(self.price_round, rounding, precision_digits=digits) == 0
        ):
            self.price_round = 0.0

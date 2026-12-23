from odoo import models


class SaleReport(models.Model):
    _name = "sale.report"
    _inherit = ["sale.report", "price.security.cost.mixin"]

    def _price_security_cost_fields(self):
        # the analysis only carries the margin, not the cost it comes from
        return super()._price_security_cost_fields() + ("margin",)

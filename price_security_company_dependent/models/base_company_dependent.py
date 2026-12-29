##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import models

# The fields price_security turns readonly in the form view, by the model that
# stores the company dependent value. The product.template ones resolve to
# product.product before the hook is called.
RESTRICTED_FIELDS = {
    "res.partner": ("specific_property_product_pricelist", "property_payment_term_id"),
    "product.product": ("standard_price",),
}


class BaseCompanyDependent(models.AbstractModel):
    _inherit = "base.company.dependent"

    def _is_company_value_readonly(self, field, record, company):
        """price_security blocks these fields in the view, so the per company
        dialog has to block them too: it edits the same value by another road."""
        if super()._is_company_value_readonly(field, record, company):
            return True
        if field.name not in RESTRICTED_FIELDS.get(field.model_name, ()):
            return False
        return self.env.user.has_group("price_security.group_only_view")

##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import api, models
from odoo.exceptions import AccessError

GROUP = "price_security.group_only_view_sale_price"


class PriceSecurityCostMixin(models.AbstractModel):
    """Keep the cost out of the paths a client reads it from, without taking it
    away from the ORM.

    The module hides the cost on the views it patches, but anything that reads
    the record without going through a view gives it back: `read`,
    `search_read`, a custom filter or grouping, the export, and the AI agent,
    which reads with the user account.

    Denying `_has_field_access` closes every path at once, but it closes it for
    the server too, and the server needs the cost: `stock_account` reads it
    with the user all over the valuation, so a restricted user could not
    validate a delivery. The value is blanked on the client read path instead,
    and the paths that give it back by inference are refused: the domain, the
    order, the groupby and the aggregates.
    """

    _name = "price.security.cost.mixin"
    _description = "Price Security Cost Fields"

    _price_security_cost_fields = ()

    def _price_security_hides_cost(self):
        return not self.env.su and self.env.user.has_group(GROUP)

    def _read_format(self, fnames, load="_classic_read"):
        res = super()._read_format(fnames, load)
        if self._price_security_hides_cost():
            for record_values in res:
                for field_name in self._price_security_cost_fields:
                    if field_name in record_values:
                        record_values[field_name] = False
        return res

    def export_data(self, fields_to_export):
        if self._price_security_hides_cost():
            for spec in fields_to_export or ():
                self._price_security_check_path(spec, "/")
        return super().export_data(fields_to_export)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, **kwargs):
        if self._price_security_hides_cost():
            self._price_security_check_domain(domain)
            self._price_security_check_order(order)
        return super()._search(domain, offset, limit, order, **kwargs)

    @api.model
    def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
        if self._price_security_hides_cost():
            self._price_security_check_domain(domain)
            self._price_security_check_domain(having)
            self._price_security_check_specs(groupby)
            self._price_security_check_specs(aggregates)
            self._price_security_check_order(order)
        return super()._read_group(domain, groupby, aggregates, having, offset, limit, order)

    @api.model
    def _price_security_check_specs(self, specs):
        for spec in specs or ():
            self._price_security_check_path(spec)

    @api.model
    def _price_security_check_domain(self, domain):
        for condition in domain or ():
            if isinstance(condition, (tuple, list)) and len(condition) == 3 and isinstance(condition[0], str):
                self._price_security_check_path(condition[0])

    @api.model
    def _price_security_check_order(self, order):
        for term in (order or "").split(","):
            if term.strip():
                self._price_security_check_path(term.split()[0])

    @api.model
    def _price_security_check_path(self, spec, separator="."):
        """Check a field expression hop by hop, on the model each hop belongs to.

        A cost field is as readable at the end of a walk as it is locally:
        "product_id.standard_price" in a domain, "product_variant_ids/standard_price"
        in an export spec. The aggregate and granularity suffixes of a read_group
        spec ("margin:sum", "date:month") are not part of the field name.
        """
        model = self
        for field_name in str(spec).split(separator):
            field_name = field_name.split(":")[0]
            if field_name in getattr(model, "_price_security_cost_fields", ()):
                raise AccessError(
                    self.env._(
                        'You do not have enough rights to access the field "%(field)s" on %(document_model)s.',
                        field=field_name,
                        document_model=model._name,
                    )
                )
            field = model._fields.get(field_name)
            if field is None or not field.comodel_name:
                break
            model = self.env[field.comodel_name]

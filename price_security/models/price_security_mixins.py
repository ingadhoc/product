##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import api, models
from odoo.exceptions import AccessError
from odoo.fields import Domain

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
    the paths that give it back by inference are refused (the domain, the order
    and the groupby), and its aggregates come back empty.
    """

    _name = "price.security.cost.mixin"
    _description = "Price Security Cost Fields"

    def _price_security_cost_fields(self):
        """Fields a restricted user must not read. A module that adds a cost
        field extends it: `return super()._price_security_cost_fields() + (...)`
        """
        return ()

    def _price_security_hides_cost(self):
        return not self.env.su and self.env.user.has_group(GROUP)

    def _read_format(self, fnames, load="_classic_read"):
        res = super()._read_format(fnames, load)
        if self._price_security_hides_cost():
            for field_name in self._price_security_cost_fields():
                if field_name in fnames:
                    for record_values in res:
                        record_values[field_name] = False
        return res

    def export_data(self, fields_to_export):
        if self._price_security_hides_cost():
            for spec in fields_to_export or ():
                self._price_security_check_path(spec)
        return super().export_data(fields_to_export)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, **kwargs):
        if self._price_security_hides_cost():
            self._price_security_check_domain(domain)
            self._price_security_check_order(order)
        return super()._search(domain, offset, limit, order, **kwargs)

    @api.model
    def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
        blanked = {}
        if self._price_security_hides_cost():
            self._price_security_check_domain(domain)
            self._price_security_check_domain(having)
            self._price_security_check_order(order)
            for spec in groupby:
                self._price_security_check_path(spec)
            blanked = self._price_security_blanked_aggregates(aggregates)
        groups = super()._read_group(domain, groupby, aggregates, having, offset, limit, order)
        return self._price_security_blank_groups(groups, blanked, len(groupby))

    @api.model
    def _read_grouping_sets(self, domain, grouping_sets, aggregates=(), order=None):
        """The pivot reads here, and one query answers every groupby at once, so
        it never goes through `_read_group`
        """
        blanked = {}
        if self._price_security_hides_cost():
            self._price_security_check_domain(domain)
            self._price_security_check_order(order)
            for groupby in grouping_sets:
                for spec in groupby:
                    self._price_security_check_path(spec)
            blanked = self._price_security_blanked_aggregates(aggregates)
        groups_list = super()._read_grouping_sets(domain, grouping_sets, aggregates, order=order)
        return [
            self._price_security_blank_groups(groups, blanked, len(groupby))
            for groupby, groups in zip(grouping_sets, groups_list)
        ]

    @api.model
    def _price_security_blanked_aggregates(self, aggregates):
        """A grouped list asks for the total of every numeric field it loaded,
        hidden columns included, so refusing the aggregate would break the list
        for the very user this protects: the total comes back empty.
        """
        return {
            index: self._read_group_empty_value(spec)
            for index, spec in enumerate(aggregates)
            if self._price_security_cost_hit(spec)
        }

    @api.model
    def _price_security_blank_groups(self, groups, blanked, groupby_count):
        """The aggregates come after the groupby values on every group row"""
        if not blanked:
            return groups
        return [
            tuple(blanked.get(index - groupby_count, value) for index, value in enumerate(group)) for group in groups
        ]

    @api.model
    def _price_security_check_domain(self, domain, prefix=""):
        for condition in Domain(domain or []).iter_conditions():
            path = prefix + condition.field_expr
            self._price_security_check_path(path)
            # `("product_variant_ids", "any", [("standard_price", ...)])` is the
            # same query as the dotted path, so it is walked as one
            if condition.operator.startswith(("any", "not any")) and isinstance(condition.value, (list, tuple, Domain)):
                self._price_security_check_domain(condition.value, prefix=path + ".")

    @api.model
    def _price_security_check_order(self, order):
        for term in (order or "").split(","):
            if term.strip():
                self._price_security_check_path(term.split()[0])

    @api.model
    def _price_security_cost_hit(self, spec):
        """Walk a field path hop by hop and return the cost field it lands on, or None.

        A cost field is as readable at the end of a walk as it is locally:
        "product_id.standard_price" in a domain, "product_variant_ids/standard_price"
        in an export spec.
        """
        model = self
        for field_name in spec.replace("/", ".").split("."):
            # the aggregate and granularity suffixes ("margin:sum", "date:month")
            # are not part of the field name
            field_name = field_name.split(":")[0]
            cost_fields = getattr(model, "_price_security_cost_fields", None)
            if cost_fields and field_name in cost_fields():
                return model._fields[field_name]
            field = model._fields.get(field_name)
            if field is None or not field.comodel_name:
                return None
            model = self.env[field.comodel_name]
        return None

    @api.model
    def _price_security_check_path(self, spec):
        field = self._price_security_cost_hit(spec)
        if field is not None:
            raise AccessError(
                self.env._(
                    'You do not have enough rights to access the field "%(field)s" on %(document_model)s.',
                    field=field.name,
                    document_model=field.model_name,
                )
            )

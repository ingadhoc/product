##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
import json

from lxml import etree
from odoo import api, fields, models


class ProductProduct(models.Model):
    _inherit = "product.product"

    product_catalog_qty = fields.Float(
        string="Quantity",
        compute="_compute_catalog_values",
    )
    product_catalog_price = fields.Float(
        string="Order Price",
        compute="_compute_catalog_values",
        readonly=True,
        help="Unit price this order charges for the product. If the product is already on the order, it is the "
        "price of its line, with any manual price and discount. If not, it is the price of the order's pricelist "
        "for one unit.",
    )
    product_catalog_min_qty = fields.Float(
        string="Supplier Min Qty",
        compute="_compute_catalog_values",
        readonly=True,
    )

    def write(self, vals):
        """
        Si en vals solo viene product_catalog_qty hacemos esto para que usuarios sin permiso de escribir
        en productos puedan modificar la cantidad
        """
        if len(vals) == 1 and "product_catalog_qty" in vals:
            qty = vals.get("product_catalog_qty")
            self._inverse_catalog_values(qty)
            return True
        return super().write(vals)

    def _compute_catalog_values(self):
        res_model = self.env.context.get("product_catalog_order_model")
        order_id = self.env.context.get("order_id")
        child_field = self.env.context.get("child_field")

        if not res_model or not order_id or not child_field:
            self.product_catalog_qty = 0
            self.product_catalog_price = 0
            self.product_catalog_min_qty = 0
            return

        order = self.env[res_model].browse(order_id)
        order_line_info = order.with_company(order.company_id)._get_product_catalog_order_line_info(
            product_ids=self.ids, child_field=child_field
        )
        for rec in self:
            rec.product_catalog_qty = order_line_info[rec.id].get("quantity")
            rec.product_catalog_price = order_line_info[rec.id].get("price")
            rec.product_catalog_min_qty = order_line_info[rec.id].get("min_qty", 0)

    def _inverse_catalog_values(self, product_catalog_qty):
        res_model = self.env.context.get("product_catalog_order_model")
        order_id = self.env.context.get("order_id")
        child_field = self.env.context.get("child_field")

        if not res_model or not order_id or not child_field:
            return

        order = self.env[res_model].browse(order_id)

        for rec in self:
            if res_model == "account.move":
                existing_lines = order.invoice_line_ids.filtered(lambda line: line.product_id.id == rec.id)
            else:
                existing_lines = order.order_line.filtered(lambda line: line.product_id.id == rec.id)
            if len(existing_lines) > 1 and product_catalog_qty > 0:
                # The quantity field is model-specific (``product_qty`` on a purchase
                # line, ``quantity`` on an invoice one) and the catalog sums it in its
                # own unit: both come from the core hooks, so the write lands on the
                # field the catalog reads back.
                catalog_uom = existing_lines._get_product_uom()
                current_qty = {line.id: line._catalog_qty(catalog_uom) for line in existing_lines}
                qty_difference = product_catalog_qty - sum(current_qty.values())
                if qty_difference >= 0:
                    first_line = existing_lines[0]
                    first_line._set_catalog_qty(current_qty[first_line.id] + qty_difference, catalog_uom)
                else:
                    remaining_to_reduce = abs(qty_difference)
                    for line in existing_lines:
                        if remaining_to_reduce <= 0:
                            break
                        can_reduce = min(current_qty[line.id], remaining_to_reduce)
                        line._set_catalog_qty(current_qty[line.id] - can_reduce, catalog_uom)
                        remaining_to_reduce -= can_reduce
            else:
                # Actualizar la información de la línea de orden
                # Call the order method with a cleared context to avoid errors on creating move line
                minimal_context = {
                    "lang": self.env.context.get("lang"),
                    "tz": self.env.context.get("tz"),
                    "uid": self.env.context.get("uid"),
                    "allowed_company_ids": self.env.context.get("allowed_company_ids"),
                }
                order = order.with_company(order.company_id)
                # Keep the unit of the existing line (or the one the catalog offers for a new
                # one): passing the product unit would change the line unit without converting
                # its quantity.
                uom_id = order._get_product_catalog_order_line_info(rec.ids, child_field=child_field)[rec.id].get(
                    "uomId"
                )
                uom = self.env["uom.uom"].browse(uom_id) or rec.uom_id
                order.with_env(self.env(context=minimal_context))._update_order_line_info(
                    rec, product_catalog_qty, uom, child_field
                )

    def increase_quantity(self):
        for rec in self:
            rec._inverse_catalog_values(rec.product_catalog_qty + 1)

    def set_catalog_min_qty(self):
        """Set the order quantity to the vendor's minimum quantity.

        The list catalog ``+`` button (:meth:`increase_quantity`) always adds
        one unit, so a line can stay below the vendor ``min_qty`` and fall back
        to the product cost instead of the vendor pricelist price. This
        dedicated button always sets the quantity to the vendor ``min_qty`` --
        whether the product is already on the order or not -- so the vendor
        price applies. The button is only shown when the vendor defines a
        ``min_qty`` greater than 1.
        """
        for rec in self:
            if rec.product_catalog_min_qty:
                rec._inverse_catalog_values(rec.product_catalog_min_qty)

    @api.model
    def get_view(self, view_id=None, view_type="form", **options):
        """
        If we came from invoice, we send in context 'force_line_edit'
        and we change list view to make editable and also field qty
        """
        res = super().get_view(view_id=view_id, view_type=view_type, **options)

        catalog_tree_view_id = self.env.ref("product_catalog_tree.product_view_tree_catalog").id

        if view_id and view_id == catalog_tree_view_id:
            doc = etree.XML(res["arch"])

            # make all fields not editable
            for node in doc.xpath("//field"):
                node.set("readonly", "1")
                modifiers = json.loads(node.get("modifiers") or "{}")
                modifiers["readonly"] = True
                node.set("modifiers", json.dumps(modifiers))

            # make qty field editable
            qty_field = doc.xpath("//field[@name='product_catalog_qty']")[0]
            qty_field.set("readonly", "false")

            for node in doc.xpath("/list"):
                node.set("edit", "true")
                node.set("create", "false")
                node.set("editable", "top")

            res["arch"] = etree.tostring(doc, encoding="unicode")
        return res

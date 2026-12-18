##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import fields, models


class IrExports(models.Model):
    _inherit = "ir.exports"

    import_compat = fields.Boolean(
        string="Import-Compatible Export",
        help="When this template is selected in the export dialog, the option to export "
        "data compatible with import is turned on, so the file can be imported back to "
        "update the same records.",
    )

##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo.tests.common import TransactionCase, tagged

from ..models.product_search_mixin import PARAM_CODE_FIRST


@tagged("post_install", "-at_install")
class TestProductCodeFirst(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # start without the setting, whatever the database had
        cls.env["ir.config_parameter"].sudo().set_param(PARAM_CODE_FIRST, False)
        cls.vendor = cls.env["res.partner"].create({"name": "Vendor"})
        cls.product = cls.env["product.product"].create({"name": "Angular Grinder", "default_code": "GRI-01"})
        cls.env["product.supplierinfo"].create(
            {
                "partner_id": cls.vendor.id,
                "product_tmpl_id": cls.product.product_tmpl_id.id,
                "product_code": "V-778",
            }
        )

    def _dropdown(self, model, term="Angular", **context):
        results = self.env[model].with_context(**context).web_name_search(term, {"display_name": {}})
        return {res["id"]: res["__formatted_display_name"] for res in results}

    def _switch(self, value):
        self.env["ir.config_parameter"].sudo().set_param(PARAM_CODE_FIRST, value)

    def test_off_keeps_the_format_of_odoo(self):
        """Without the setting, and with a parameter holding the text "False", the code goes after the name."""
        template = self.product.product_tmpl_id
        self.assertEqual(self._dropdown("product.product")[self.product.id], "Angular Grinder\t--GRI-01--")
        self.assertEqual(self._dropdown("product.template")[template.id], "Angular Grinder\t--GRI-01--")
        self._switch("False")
        self.assertEqual(self._dropdown("product.product")[self.product.id], "Angular Grinder\t--GRI-01--")

    def test_on_puts_the_code_first(self):
        """With the setting, the code goes first and in grey, on the variant and on the template."""
        self._switch(True)
        template = self.product.product_tmpl_id
        self.assertEqual(self._dropdown("product.product")[self.product.id], "--GRI-01--\u2003Angular Grinder")
        self.assertEqual(self._dropdown("product.template")[template.id], "--GRI-01--\u2003Angular Grinder")

    def test_on_leaves_a_product_without_code_alone(self):
        """No code, nothing to move: the dropdown shows the name."""
        self._switch(True)
        product = self.env["product.product"].create({"name": "Bench Vise"})
        self.assertEqual(self._dropdown("product.product", "Bench")[product.id], "Bench Vise")

    def test_on_keeps_the_vendor_code_in_purchases(self):
        """The vendor code still wins when the line passes the vendor."""
        self._switch(True)
        dropdown = self._dropdown("product.product", partner_id=self.vendor.id)
        self.assertEqual(dropdown[self.product.id], "--V-778--\u2003Angular Grinder")

    def test_on_moves_every_vendor_code(self):
        """A vendor with several codes for the product: each one goes first and in grey."""
        self._switch(True)
        self.env["product.supplierinfo"].create(
            {
                "partner_id": self.vendor.id,
                "product_tmpl_id": self.product.product_tmpl_id.id,
                "product_code": "V-779",
                "product_name": "Big Grinder",
            }
        )
        dropdown = self._dropdown("product.product", partner_id=self.vendor.id)
        self.assertEqual(dropdown[self.product.id], "--V-778--\u2003Angular Grinder, --V-779--\u2003Big Grinder")

    def test_other_specifications_are_left_alone(self):
        """When the client asks for more than the name, there is no formatted name to change."""
        self._switch(True)
        results = self.env["product.product"].web_name_search("Angular", {"display_name": {}, "default_code": {}})
        self.assertEqual(results[0]["display_name"], "[GRI-01] Angular Grinder")
        self.assertNotIn("__formatted_display_name", results[0])

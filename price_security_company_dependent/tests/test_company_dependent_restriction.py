from odoo import Command
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestCompanyDependentRestriction(TransactionCase):
    """The per company dialog edits the same values the form view blocks."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company_a = cls.env.company
        cls.company_b = cls.env["res.company"].create({"name": "Price security second company"})
        companies = cls.company_a + cls.company_b
        cls.pricelist = cls.env["product.pricelist"].create(
            {"name": "Price security shared pricelist", "company_id": False}
        )
        cls.payment_term = cls.env["account.payment.term"].create(
            {"name": "Price security shared term", "company_id": False}
        )
        cls.partner = cls.env["res.partner"].create({"name": "Price security partner"})
        cls.product = cls.env["product.product"].create(
            {"name": "Price security product", "list_price": 150.0, "standard_price": 100.0}
        )
        groups = (
            "base.group_user,base.group_multi_company,"
            "sales_team.group_sale_salesman_all_leads,product.group_product_manager,"
            "product.group_product_pricelist,account.group_account_invoice"
        )
        cls.restricted_user = new_test_user(
            cls.env,
            login="price_security_cd_restricted",
            groups=groups + ",price_security.group_only_view",
            company_id=cls.company_a.id,
            company_ids=[Command.set(companies.ids)],
        )
        cls.free_user = new_test_user(
            cls.env,
            login="price_security_cd_free",
            groups=groups,
            company_id=cls.company_a.id,
            company_ids=[Command.set(companies.ids)],
        )
        # product_management_group asks for its own group to write a product,
        # and it is not a dependency: the group is only there when it is installed
        products_management = cls.env.ref(
            "product_management_group.group_products_management", raise_if_not_found=False
        )
        if products_management:
            (cls.restricted_user + cls.free_user).write({"group_ids": [Command.link(products_management.id)]})

    def _helper(self, user):
        return (
            self.env["base.company.dependent"]
            .with_user(user)
            .with_context(allowed_company_ids=(self.company_a + self.company_b).ids)
        )

    def _set(self, user, model, record, field_name, value):
        return self._helper(user).set_company_dependent_values(
            model, record.id, field_name, {str(self.company_b.id): value}
        )

    def test_the_pricelist_cells_are_readonly(self):
        values = self._helper(self.restricted_user).get_company_dependent_values(
            "res.partner", self.partner.id, "specific_property_product_pricelist"
        )
        self.assertEqual(len(values["values"]), 2)
        self.assertTrue(all(row["readonly"] for row in values["values"]))

    def test_the_pricelist_is_not_written(self):
        """A readonly cell hidden only in the client would leave the RPC open"""
        result = self._set(
            self.restricted_user, "res.partner", self.partner, "specific_property_product_pricelist", self.pricelist.id
        )
        self.assertFalse(result["saved"])
        self.assertEqual([skipped["id"] for skipped in result["skipped"]], [self.company_b.id])
        self.partner.invalidate_recordset()
        self.assertFalse(self.partner.with_company(self.company_b).specific_property_product_pricelist)

    def test_the_payment_term_is_not_written(self):
        result = self._set(
            self.restricted_user, "res.partner", self.partner, "property_payment_term_id", self.payment_term.id
        )
        self.assertFalse(result["saved"])
        self.partner.invalidate_recordset()
        self.assertFalse(self.partner.with_company(self.company_b).property_payment_term_id)

    def test_the_cost_is_not_written(self):
        """The second company has no cost of its own: it must not get one here"""
        before = self.product.with_company(self.company_b).standard_price
        result = self._set(self.restricted_user, "product.product", self.product, "standard_price", 7.0)
        self.assertFalse(result["saved"])
        self.product.invalidate_recordset()
        self.assertEqual(self.product.with_company(self.company_b).standard_price, before)

    def test_a_user_without_the_restriction_still_writes(self):
        values = self._helper(self.free_user).get_company_dependent_values(
            "res.partner", self.partner.id, "specific_property_product_pricelist"
        )
        self.assertFalse(any(row["readonly"] for row in values["values"]))
        result = self._set(
            self.free_user, "res.partner", self.partner, "specific_property_product_pricelist", self.pricelist.id
        )
        self.assertEqual(result["saved"], [self.company_b.id])
        self.partner.invalidate_recordset()
        self.assertEqual(self.partner.with_company(self.company_b).specific_property_product_pricelist, self.pricelist)

    def test_another_company_dependent_field_is_untouched(self):
        """Only what price_security blocks: the rest of the dialog keeps working"""
        values = self._helper(self.restricted_user).get_company_dependent_values(
            "res.partner", self.partner.id, "property_account_position_id"
        )
        self.assertFalse(any(row["readonly"] for row in values["values"]))

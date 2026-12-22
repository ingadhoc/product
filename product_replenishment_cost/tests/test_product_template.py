from unittest.mock import Mock, patch

import psycopg2
from odoo.service.model import MAX_TRIES_ON_CONCURRENCY_FAILURE
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger

_RETRY_LOGGER = "odoo.addons.product_replenishment_cost.models.product_template"


class TestProductTemplate(TransactionCase):
    def setUp(self):
        super(TestProductTemplate, self).setUp()
        self.ProductTemplate = self.env["product.template"]
        self.ResCurrency = self.env["res.currency"]
        self.ProductSupplierInfo = self.env["product.supplierinfo"]
        self.ResPartner = self.env["res.partner"]
        self.ReplenishmentCostRule = self.env["product.replenishment_cost.rule"]

        self.currency1 = self.ResCurrency.create({"name": "CUR1", "symbol": "**C1**", "rate": 1.0})
        self.currency2 = self.ResCurrency.create({"name": "CUR2", "symbol": "**C2**", "rate": 1.5})

        self.replenishment_cost_rule = self.ReplenishmentCostRule.create(
            {"name": "Test Rule", "item_ids": [(0, 0, {"sequence": 1, "percentage_amount": 10.0})]}
        )

        self.supplier = self.ResPartner.create(
            {
                "name": "Test Supplier",
            }
        )

        self.product_template = self.ProductTemplate.create(
            {
                "name": "Test Product",
                "standard_price": 100.0,
                "replenishment_base_cost": 80.0,
                "replenishment_base_cost_currency_id": self.currency1.id,
                "replenishment_cost_type": "manual",
                "replenishment_cost_rule_id": self.replenishment_cost_rule.id,
            }
        )

        def test_compute_replenishment_cost(self):
            self.product_template._compute_replenishment_cost()
            self.assertEqual(self.product_template.replenishment_cost, 80.0)
            self.assertEqual(self.product_template.replenishment_base_cost_on_currency, 80.0)

        def test_compute_supplier_data(self):
            self.supplier_info1 = self.ProductSupplierInfo.create(
                {
                    "product_tmpl_id": self.product_template.id,
                    "partner_id": self.supplier.id,
                    "currency_id": self.currency1.id,
                    "net_price": 120.0,
                    "last_date_price_updated": "2024-01-01",
                }
            )
            self.supplier_info2 = self.ProductSupplierInfo.create(
                {
                    "product_tmpl_id": self.product_template.id,
                    "partner_id": self.supplier.id,
                    "currency_id": self.currency2.id,
                    "net_price": 100.0,
                    "last_date_price_updated": "2024-08-01",
                }
            )

            self.product_template.replenishment_cost_type = "last_supplier_price"
            self.product_template._compute_supplier_data()

            self.assertEqual(self.product_template.supplier_price, 100.0)
            self.assertEqual(self.product_template.supplier_currency_id, self.currency2)

        def test_replenishment_cost_last_update(self):
            initial_update_time = self.product_template.replenishment_cost_last_update

            self.product_template.write({"replenishment_base_cost": 90.0})
            self.product_template._compute_replenishment_cost()

            new_update_time = self.product_template.replenishment_cost_last_update

            self.assertNotEqual(new_update_time, initial_update_time)
            self.assertGreater(new_update_time, initial_update_time)


class TestUpdateCostFromReplenishmentCost(TransactionCase):
    def setUp(self):
        super(TestUpdateCostFromReplenishmentCost, self).setUp()
        self.ProductTemplate = self.env["product.template"]
        self.product_template = self.ProductTemplate.create(
            {
                "name": "Test Product",
                "standard_price": 100.0,
                "replenishment_base_cost": 80.0,
                "replenishment_base_cost_currency_id": self.env.ref("base.USD").id,
                "replenishment_cost_type": "manual",
                "currency_id": self.env.ref("base.EUR").id,
            }
        )

    def test_update_cost_from_replenishment_cost(self):
        product = self.env["product.product"].create(
            {
                "product_tmpl_id": self.product_template.id,
                "standard_price": 100.0,
                "currency_id": self.env.ref("base.EUR").id,
            }
        )

        self.product_template._update_cost_from_replenishment_cost()

        self.assertEqual(product.standard_price, 80.0)


<<<<<<< 6184f3f3a797de7c7091c87750cb388a982c0bc7
class TestReplenishmentCostUom(TransactionCase):
    def test_supplier_price_converted_to_product_uom_before_rule(self):
        uom_kg = self.env.ref("uom.product_uom_kgm")
        uom_lb = self.env.ref("uom.product_uom_lb")
        rule = self.env["product.replenishment_cost.rule"].create(
            {
                "name": "Freight",
                "item_ids": [(0, 0, {"name": "Freight", "percentage_amount": 40.0, "fixed_amount": 2.0})],
            }
        )
        product = self.env["product.template"].create(
            {
                "name": "Product in kg bought in lb",
                "uom_id": uom_kg.id,
                "replenishment_cost_type": "supplier_price",
                "replenishment_cost_rule_id": rule.id,
                "seller_ids": [
                    (
                        0,
                        0,
                        {
                            "partner_id": self.env["res.partner"].create({"name": "Lb Supplier"}).id,
                            "price": 9.01,
                            "product_uom_id": uom_lb.id,
                            "currency_id": self.env.company.currency_id.id,
                        },
                    )
                ],
            }
        )

        self.assertEqual(product.supplier_price, 9.01)
        self.assertEqual(product.supplier_uom_id, uom_lb)
        # 9.01 per lb = 19.86 per kg; the rule (fixed amount included) applies per kg
        self.assertAlmostEqual(product.replenishment_base_cost_on_currency, 19.86, places=2)
        self.assertAlmostEqual(product.replenishment_cost, 19.8637 * 1.4 + 2.0, places=2)


class TestCronUpdateCostRetry(TransactionCase):
    """Reintento del cron ante errores de concurrencia de PostgreSQL.
||||||| 4171e3f7f1aec3b3768c41752860940fd7081253
class TestCronUpdateCostRetry(TransactionCase):
    """Reintento del cron ante errores de concurrencia de PostgreSQL.
=======
class TestConcurrencyRetry(TransactionCase):
    """A real SerializationFailure can't be forced reliably: the failure is injected, and
    cr.rollback (forbidden in tests) and time.sleep are patched."""
>>>>>>> 46c0761548ec14b96e93c3774cc84176abdece70

    def setUp(self):
        super().setUp()
        # retry only applies inside the cron worker, which sets cron_id in the context
        self.ProductTemplate = self.env["product.template"].with_context(cron_id=1)
        self.rollback = self.startPatcher(patch.object(self.env.cr, "rollback"))
        self.startPatcher(patch("time.sleep"))

    @mute_logger(_RETRY_LOGGER)
<<<<<<< 6184f3f3a797de7c7091c87750cb388a982c0bc7
    def test_cron_retries_and_succeeds_on_serialization_failure(self):
        ProductTemplate = self.env["product.template"]
        calls = {"n": 0}

        def _flaky(*args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 1:
                raise psycopg2.errors.SerializationFailure()
            return True

        with patch.object(
            type(ProductTemplate),
            "_cron_update_cost_from_replenishment_cost",
            side_effect=_flaky,
        ), patch.object(self.env.cr, "rollback", lambda: None), patch(
            "time.sleep", lambda *args: None
        ), self.enter_registry_test_mode():
            result = ProductTemplate.cron_update_cost_from_replenishment_cost(company_ids=[self.env.company.id])

        # un fallo transitorio + un reintento exitoso
        self.assertEqual(calls["n"], 2)
        self.assertTrue(result)
||||||| 4171e3f7f1aec3b3768c41752860940fd7081253
    def test_cron_retries_and_succeeds_on_serialization_failure(self):
        ProductTemplate = self.env["product.template"]
        calls = {"n": 0}

        def _flaky(*args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 1:
                raise psycopg2.errors.SerializationFailure()
            return True

        with patch.object(
            type(ProductTemplate),
            "_cron_update_cost_from_replenishment_cost",
            side_effect=_flaky,
        ), patch.object(self.env.cr, "rollback", lambda: None), patch("time.sleep", lambda *args: None):
            result = ProductTemplate.cron_update_cost_from_replenishment_cost(company_ids=[self.env.company.id])

        # un fallo transitorio + un reintento exitoso
        self.assertEqual(calls["n"], 2)
        self.assertTrue(result)
=======
    def test_retries_and_succeeds_on_serialization_failure(self):
        func = Mock(side_effect=[psycopg2.errors.SerializationFailure(), True])
        self.assertTrue(self.ProductTemplate._run_with_concurrency_retry(func, "test"))
        self.assertEqual(func.call_count, 2)
        self.assertEqual(self.rollback.call_count, 1)
>>>>>>> 46c0761548ec14b96e93c3774cc84176abdece70

    @mute_logger(_RETRY_LOGGER)
    def test_reraises_after_max_retries(self):
        func = Mock(side_effect=psycopg2.errors.SerializationFailure)
        with self.assertRaises(psycopg2.errors.SerializationFailure):
            self.ProductTemplate._run_with_concurrency_retry(func, "test")
        self.assertEqual(func.call_count, MAX_TRIES_ON_CONCURRENCY_FAILURE)
        self.assertEqual(self.rollback.call_count, MAX_TRIES_ON_CONCURRENCY_FAILURE)

    def test_no_retry_outside_cron_worker(self):
        func = Mock(side_effect=psycopg2.errors.SerializationFailure)
        with self.assertRaises(psycopg2.errors.SerializationFailure):
            self.env["product.template"]._run_with_concurrency_retry(func, "test")
        self.assertEqual(func.call_count, 1)
        self.rollback.assert_not_called()

<<<<<<< 6184f3f3a797de7c7091c87750cb388a982c0bc7
        with patch.object(
            type(ProductTemplate),
            "_cron_update_cost_from_replenishment_cost",
            side_effect=_always_fail,
        ), patch.object(self.env.cr, "rollback", lambda: None), patch(
            "time.sleep", lambda *args: None
        ), self.enter_registry_test_mode():
            with self.assertRaises(psycopg2.errors.SerializationFailure):
                ProductTemplate.cron_update_cost_from_replenishment_cost(company_ids=[self.env.company.id])

        # se agotan los MAX_TRIES intentos antes de relanzar
        self.assertEqual(calls["n"], MAX_TRIES_ON_CONCURRENCY_FAILURE)
||||||| 4171e3f7f1aec3b3768c41752860940fd7081253
        with patch.object(
            type(ProductTemplate),
            "_cron_update_cost_from_replenishment_cost",
            side_effect=_always_fail,
        ), patch.object(self.env.cr, "rollback", lambda: None), patch("time.sleep", lambda *args: None):
            with self.assertRaises(psycopg2.errors.SerializationFailure):
                ProductTemplate.cron_update_cost_from_replenishment_cost(company_ids=[self.env.company.id])

        # se agotan los MAX_TRIES intentos antes de relanzar
        self.assertEqual(calls["n"], MAX_TRIES_ON_CONCURRENCY_FAILURE)
=======
    @mute_logger(_RETRY_LOGGER)
    def test_cron_update_cost_retries(self):
        batch = self.startPatcher(
            patch.object(
                type(self.ProductTemplate),
                "_cron_update_cost_from_replenishment_cost",
                side_effect=[psycopg2.errors.SerializationFailure(), True],
            )
        )
        self.assertTrue(
            self.ProductTemplate.cron_update_cost_from_replenishment_cost(company_ids=[self.env.company.id])
        )
        self.assertEqual(batch.call_count, 2)
>>>>>>> 46c0761548ec14b96e93c3774cc84176abdece70

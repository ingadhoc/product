from unittest.mock import patch

import psycopg2
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger


class TestCronUpdatePricesRetry(TransactionCase):
    """The retry itself is tested in product_replenishment_cost; here only that this cron uses it."""

    @mute_logger("odoo.addons.product_replenishment_cost.models.product_template")
    def test_cron_update_prices_retries(self):
        ProductTemplate = self.env["product.template"].with_context(cron_id=1)
        self.startPatcher(patch.object(self.env.cr, "rollback"))
        self.startPatcher(patch("time.sleep"))
        batch = self.startPatcher(
            patch.object(
                type(ProductTemplate),
                "_cron_update_prices_from_planned",
                side_effect=[psycopg2.errors.SerializationFailure(), True],
            )
        )
        self.assertTrue(ProductTemplate.cron_update_prices_from_planned())
        self.assertEqual(batch.call_count, 2)

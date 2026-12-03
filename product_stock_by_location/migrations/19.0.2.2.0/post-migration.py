import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    # Any internal location already shown means the stored values are a choice, not the old default.
    cr.execute(
        """
        SELECT 1
          FROM stock_location
         WHERE usage = 'internal'
           AND show_stock_on_products
         LIMIT 1
        """
    )
    if cr.fetchone():
        _logger.info("show_stock_on_products already configured on this database, nothing to backfill")
        return

    cr.execute(
        """
        UPDATE stock_location
           SET show_stock_on_products = TRUE
         WHERE usage = 'internal'
           AND show_stock_on_products IS NOT TRUE
        """
    )
    _logger.info("show_stock_on_products set on %s internal locations", cr.rowcount)

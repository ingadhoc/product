import logging

_logger = logging.getLogger(__name__)

# When default=True was merged; locations created after it start shown without anyone touching them.
DEFAULT_TRUE_SINCE = "2026-07-15 12:03:43"


def migrate(cr, version):
    # A customer choice is what the default does not explain: shown before the default, or hidden after it.
    cr.execute(
        """
        SELECT 1
          FROM stock_location
         WHERE usage = 'internal'
           AND active
           AND (
                (show_stock_on_products AND create_date < %(since)s)
             OR (show_stock_on_products IS NOT TRUE AND create_date >= %(since)s)
           )
         LIMIT 1
        """,
        {"since": DEFAULT_TRUE_SINCE},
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

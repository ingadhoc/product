.. |company| replace:: ADHOC SA

.. |company_logo| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-logo.png
   :alt: ADHOC SA
   :target: https://www.adhoc.com.ar

.. |icon| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-icon.png

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.png
   :target: https://www.gnu.org/licenses/agpl
   :alt: License: AGPL-3

==============
Price Security
==============

#. Creates a new permission to restrict the users that can modify the prices
of the products.
#. Asociate to each user a list of pricelist and the correspoding discounts they
can apply to sale orders and invoices. A line with a pricelist applies to that
pricelist; a line with no pricelist is the default for every pricelist without a
line of its own. If neither exists, the limits of one of the configured lines are
applied, so a discount set for a single pricelist still restricts all the others.
#. Allow the posibility to mark products so that anyone can modify their price in
a sale order.
#. Add a sequence field on pricelist and payment term (you can only assign pricelist or terms of lower priority than partner default one).

Installation
============

To install this module, you need to:

#. Just install this module.

Configuration
=============

To configure this module, you need to:

#. Set 'Restrict Prices' for users you want to restrict.
#. For the same users, configure discounts range on "Discounts Permissions" users tab.

Usage
=====

To use this module, you need to:

For users with price restriction, it restricts:
#. on sales orders: change payment term or pricelist
#. on sales order lines: change unit price and set limits on discount (limits configured on user)
#. on partners: change payment term or pricelist
#. on invoices: change unit price
#. on invoice lines: change unit price and set limits on discount (limits configured on user)
#. on product: change price
#. on pricelists: change the pricelist and its rules, which are what actually sets the price

For users with "Only see: sale price", it also hides the cost from the lists they can
reach: the accounting cost and the inventory valuation columns (unit cost and total
value) on the product and stock report lists, the value on the quant lists, and the
valuation fields on the lot form. The secondary currency counterparts added by
stock_currency_valuation are hidden too when that module is installed.

The cost is also kept out of the paths a client reads it from: it comes back empty on
read, search_read and web_read, and filtering, sorting, grouping or exporting by it is
refused. The server still reads it, so the valuation and the margin keep working.

Note that the rest is interface level security: any other field hidden from a view can
still be reached through exports, filters or groupings.

.. image:: https://odoo-community.org/website/image/ir.attachment/5784_f2813bd/datas
   :alt: Try me on Runbot
   :target: http://runbot.adhoc.com.ar/

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/ingadhoc/product/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smashing it by providing a detailed and welcomed feedback.

Credits
=======

Images
------

* |company| |icon|

Contributors
------------

Maintainer
----------

|company_logo|

This module is maintained by the |company|.

To contribute to this module, please visit https://www.adhoc.com.ar.

.. |company| replace:: ADHOC SA

.. |company_logo| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-logo.png
   :alt: ADHOC SA
   :target: https://www.adhoc.com.ar

.. |icon| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-icon.png

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.png
   :target: https://www.gnu.org/licenses/agpl
   :alt: License: AGPL-3

===============================================
Price Security with company dependent values
===============================================

This module is an integration of Price Security with Base Company Dependent UX.

Price Security blocks the price fields in the form view. The building icon that
Base Company Dependent UX adds next to a company dependent field opens a dialog
that edits the same value by another road, so a restricted user with more than
one company could still change it there.

This module answers the ``_is_company_value_readonly`` hook of that dialog for
the fields Price Security blocks, so their cells are shown with a lock and the
backend refuses the write even if it arrives by RPC.

Installation
============

To install this module, you need to:

#. Nothing: it installs itself when Price Security and Base Company Dependent UX
   are both installed.

Configuration
=============

To configure this module, you need to:

#. Nothing, it takes the groups already configured in Price Security.

Usage
=====

To use this module, you need to:

For users with the "Solo ver: precio venta y compra" restriction, the per company
dialog is read only on:

* the assigned pricelist of a partner (``specific_property_product_pricelist``)
* the payment term of a partner (``property_payment_term_id``)
* the cost of a product (``standard_price``)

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

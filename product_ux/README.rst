.. |company| replace:: ADHOC SA

.. |company_logo| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-logo.png
   :alt: ADHOC SA
   :target: https://www.adhoc.com.ar

.. |icon| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-icon.png

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.png
   :target: https://www.gnu.org/licenses/agpl
   :alt: License: AGPL-3

=================
Product Usability
=================

Several Improvements to products:

#. Now the field "Active" (Archive) keeps tracking in chatter.
#. Incorporates the possibility to search a product by the vendor product code in the product.template and product.product models.
#. Add smart button from pricelist to pricelists items.
#. Add product warranty field that was deprecated by odoo.
#. Add new field "Description" on product UOMs.
#. Incorporates the possibility to search the Pricelist Price of products in the tree view.
#. Renders the Dymo product label report in batches so large print jobs (thousands of labels) do not crash wkhtmltopdf by memory.
#. Lets a consultant choose up to 3 extra product fields in Settings, so the autocomplete of the product field also finds by them. Several words, in any order and spread across those fields, are resolved in a single query. Without configuration the search behaves exactly like Odoo. Fields that Odoo cannot search (HTML, attachments, neither stored nor searchable, or that the user configuring them cannot read, on any step of the path) are rejected when saving, and a path that reaches a model the user cannot read is skipped for that user instead of breaking the autocomplete. Be careful on a very large catalogue: the extra query reads it whole, so measure before turning this on.
#. Lets a consultant show the internal reference first in the product autocomplete, in grey and before the name, instead of after the name as Odoo shows it since version 19. It is a setting for the whole database, off by default, and it does not change how the selected product is shown on the line.
#. Adds the export template "Actualización masiva de precios" for pricelist rules. It exports only the fields needed to update the prices (external ID, what the rule applies to, minimum quantity, computation, fixed price, discount, price discount, start and end dates), so the file can be edited and imported back to update the same rules without duplicating them. The column of what the rule applies to is only there to read it: the import skips it, so a rule never moves to another product with the same name.
#. Export templates can be marked as import-compatible: when one of them is selected in the export dialog, the option "I want to update data (import-compatible export)" is turned on.

Installation
============

To install this module, you need to:

#. Just install this module.

Configuration
=============

To configure this module, you need to:

#. Optionally set the system parameter ``product_ux.dymo_label_batch_size`` (default 200) to tune how many Dymo labels are rendered per wkhtmltopdf call.

Usage
=====

To use this module, you need to:

#. To update the prices of a pricelist in bulk, open the pricelist, click on "Elementos de tarifa", select the rules and export them with the template "Actualización masiva de precios". Edit the prices in the file and import it back on the same list. On rules computed as "Discount" the percentage goes in "Percentage Price"; on rules computed as "Formula" it goes in "Price Discount", where a markup is written as a negative discount (a 40 % markup is -40).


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

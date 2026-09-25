##############################################################################
#
#    Copyright (C) 2015  ADHOC SA  (http://www.adhoc.com.ar)
#    All Rights Reserved.
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
{
    "name": "Product UX",
<<<<<<< 1e6ac340adb8640433116373ce957abf765fefea
    "version": "20.0.1.0.0",
||||||| 9e7ea9026fe1ceb2aa764b47955c7e1c409720c3
    "version": "19.0.1.2.0",
=======
    "version": "19.0.1.3.0",
>>>>>>> 24f45f6d6fc63e4ed84c0cd5f6841b701faf66cf
    "category": "Products",
    "sequence": 14,
    "summary": "",
    "author": "ADHOC SA",
    "website": "www.adhoc.com.ar",
    "license": "AGPL-3",
    "images": [],
    "depends": [
        "product",
    ],
    "data": [
        "views/res_config_settings_views.xml",
        "views/product_template_views.xml",
        "views/product_product_views.xml",
        "views/product_pricelist_item_view.xml",
        "views/product_pricelist_view.xml",
        "views/uom_uom_views.xml",
    ],
    "demo": [
        "demo/product_pricelist_demo.xml",
    ],
    "installable": True,
    "auto_install": False,
    "application": False,
}

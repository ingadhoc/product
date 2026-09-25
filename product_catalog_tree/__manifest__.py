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
    "name": "Product Catalog Tree",
<<<<<<< 1e6ac340adb8640433116373ce957abf765fefea
    "version": "20.0.1.0.0",
||||||| 9e7ea9026fe1ceb2aa764b47955c7e1c409720c3
    "version": "19.0.1.4.0",
=======
    "version": "19.0.1.5.0",
>>>>>>> 8a71d8ba190c35c4d3b1adfb82baa08c74648bda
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
        "views/product_product_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "product_catalog_tree/static/src/*.js",
            "product_catalog_tree/static/src/*.xml",
        ],
    },
    "installable": True,
    "auto_install": False,
    "application": False,
}

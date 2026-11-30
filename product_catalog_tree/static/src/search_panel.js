/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ProductCatalogSearchPanel } from "@product/product_catalog/search/search_panel";

patch(ProductCatalogSearchPanel.prototype, {
    buildSection() {
        // The catalog list swaps the catalog search view, so the attributes filter section may be missing
        if (!this.env.searchModel.filters.length) {
            return new Map();
        }
        return super.buildSection();
    },
});

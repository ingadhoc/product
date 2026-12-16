import { patch } from "@web/core/utils/patch";
import { ExportDataDialog } from "@web/views/view_dialogs/export_data_dialog";

patch(ExportDataDialog.prototype, {
    async onChangeExportList(ev) {
        const template = this.templates.find((t) => t.id === Number(ev.target.value));
        if (template?.import_compat && !this.isCompatible) {
            // reloading the fields as import-compatible loads the selected template again
            this.state.templateId = template.id;
            this.state.isEditingTemplate = false;
            return this.onToggleCompatibleExport(true);
        }
        return super.onChangeExportList(ev);
    },
});

frappe.ui.form.on('Sales Invoice', {
    refresh(frm) {

        console.log("ZATCA JS LOADED");

        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__('ZATCA PDF'), function() {

                window.open(
                    `/api/method/pdf_archive.pdf_archive.api.generate_zatca_pdf?doctype=${frm.doctype}&name=${frm.doc.name}`
                );

            }, __('Print'));
        }
    }
});
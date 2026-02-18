frappe.ui.form.on("Item", {

    setup: function(frm) {

        frm.set_query("warehouse", "item_detail", function(doc, cdt, cdn) {

            let row = frappe.get_doc(cdt, cdn);

            if (!row.company) {
                return;
            }

            return {
                filters: {
                    company: row.company
                }
            };
        });

    }

});

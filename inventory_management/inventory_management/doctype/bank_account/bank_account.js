frappe.ui.form.on("Bank Account", {
    refresh: function(frm) {
        if (!frm.is_new()) {
            frm.set_df_property("account_type", "read_only", 1);
            frm.set_df_property("account_holder", "read_only", 1);
        }
    }
});

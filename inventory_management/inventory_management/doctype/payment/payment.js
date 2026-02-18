frappe.ui.form.on("Payment", {

    refresh: function(frm) {
        account_type_opt(frm);
        calculate_totals(frm);
    },

    payment_type: function(frm) {
        account_type_opt(frm);
    },

    on_submit: function(frm) {
        if (frm.doc.payment_type === "Purchase") {
            frappe.set_route("Form", "Purchase", frm.doc.bill_id);
        }
        if (frm.doc.payment_type === "Sales") {
            frappe.set_route("Form", "Sales", frm.doc.bill_id);
        }
    }

});


frappe.ui.form.on("Payment Detail", {

    debit: function(frm) {
        calculate_totals(frm);
    },

    credit: function(frm) {
        calculate_totals(frm);
    }

});


function calculate_totals(frm) {

    let total_debit = 0;
    let total_credit = 0;

    (frm.doc.payment_detail || []).forEach(function(row) {
        total_debit += row.debit || 0;
        total_credit += row.credit || 0;
    });

    frm.set_value("total_debit", total_debit);
    frm.set_value("total_credit", total_credit);
}


function account_type_opt(frm) {

    if (!frm.fields_dict.payment_detail) return;

    let options = ["Company", "Supplier", "Customer"];

    if (frm.doc.payment_type === "Purchase") {
        options = ["Company", "Supplier"];
    }
    else if (frm.doc.payment_type === "Sales") {
        options = ["Company", "Customer"];
    }

    frm.fields_dict.payment_detail.grid.update_docfield_property(
        "account_type",
        "options",
        options.join("\n")
    );

    frm.refresh_field("payment_detail");
}

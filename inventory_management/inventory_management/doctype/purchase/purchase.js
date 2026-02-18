frappe.ui.form.on('Purchase Item', {
    quantity(frm, cdt, cdn) {
        calculate_amount(frm,cdt, cdn);
    },
    price(frm, cdt, cdn) {
        calculate_amount(frm,cdt, cdn);
    }
});

function calculate_amount(frm,cdt, cdn) {
    let row = frappe.get_doc(cdt, cdn);
    frappe.model.set_value(cdt, cdn, 'amount', row.quantity * row.price);
    
    let total = 0;
    frm.doc.item.forEach(function(d) {
        total += d.amount;
    })
    frm.set_value('total_amount', total)
    frm.set_value('outstanding_amount', total)
}

frappe.ui.form.on('Purchase', {
    refresh: function(frm) {
        if (frm.doc.docstatus === 0 && !frm.is_new()) {
            frm.toggle_display("make_payment", true);
        } else {
            frm.toggle_display("make_payment", false);
        }
    },
    after_save: function(frm) {
        frappe.msgprint("Make Payment")
    },
    
    make_payment: function(frm) {
        let amount = frm.doc.total_amount || 0;
        let payment_rows = [
            {
                type: "Debit",
                account_type: "Supplier",
                account: frm.doc.supplier,
                debit: amount,
                credit: 0
            },
            {
                type: "Credit",
                account_type: "Company",
                account: frm.doc.company,
                debit: 0,
                credit: amount
            }
        ];

        let total_debit = 0;
        let total_credit = 0;

        payment_rows.forEach(function(row) {
            total_debit += row.debit || 0;
            total_credit += row.credit || 0;
        });

        frappe.new_doc('Payment', {
            company: frm.doc.company,
            payment_type: "Purchase",
            bill_id: frm.doc.name,
            supplier: frm.doc.supplier,
            total_amount: frm.doc.total_amount,
            payment_detail: payment_rows,
            total_debit: total_debit,
            total_credit: total_credit
        });

}

})

frappe.ui.form.on("Purchase", {

    onload: function(frm) {
        set_purchase_filters(frm);
    },

    company: function(frm) {
        frm.set_value("warehouse", "");
        frm.clear_table("item");

        set_purchase_filters(frm);
    },

    warehouse: function(frm) {
        frm.clear_table("item");

        set_purchase_filters(frm);
    }

});


function set_purchase_filters(frm) {
    frm.set_query("warehouse", function() {

        if (!frm.doc.company) {
            return;
        }

        return {
            filters: {
                company: frm.doc.company
            }
        };
    });

    frm.set_query("item", "item", function(doc, cdt, cdn) {

        if (!frm.doc.company || !frm.doc.warehouse) {
            return;
        }

        return {
            filters: {
                company: frm.doc.company,
                warehouse: frm.doc.warehouse
            }
        };
    });

}





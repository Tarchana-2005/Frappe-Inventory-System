frappe.ui.form.on('Sales Item', {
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
        total += d.amount
    })
    frm.set_value('total_amount', total)
}

frappe.ui.form.on('Sales', {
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
        frappe.new_doc('Payment', {
            company : frm.doc.company,
            customer : frm.doc.customer,
            payment_type: "Sales",
            bill_id : frm.doc.name,
            supplier: frm.doc.supplier,
            total_amount: frm.doc.total_amount,

            payment_detail: [
                {
                    type: "Debit",
                    account_type: "Company",
                    account: frm.doc.company,
                    debit: 0,
                    credit: frm.doc.total_amount
                },
                {
                    type: "Credit",
                    account_type: "Customer",
                    account: frm.doc.customer,
                    debit: frm.doc.total_amount,
                    credit: 0
                },
            ]
        })
    }
})

frappe.ui.form.on("Sales", {

    onload: function(frm) {
        set_sales_filters(frm);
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


function set_sales_filters(frm) {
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

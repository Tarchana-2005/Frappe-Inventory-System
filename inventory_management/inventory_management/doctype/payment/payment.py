# Copyright (c) 2026, Tarchana and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Payment(Document):
    def validate(self):
        if self.total_debit != self.total_credit:
            frappe.throw("Total debit and Total Credit should be equal")

    def on_submit(self):
        company_doc = frappe.get_doc("Company", self.company)
        bank_doc = frappe.get_doc("Bank Account", company_doc.bank_account)
	
        if self.payment_type == "Purchase" and self.bill_id:
            if bank_doc.bank_balance < self.total_amount:
                frappe.throw("Insufficient bank balance")
                
            bank_doc.bank_balance -= self.total_amount
            bank_doc.save()

            purchase_doc = frappe.get_doc("Purchase", self.bill_id)
            if purchase_doc.docstatus == 0:
                purchase_doc.payment_status = "Paid"
                purchase_doc.save()
                purchase_doc.submit()
                frappe.msgprint("Your Payment is Completed")

        # if self.payment_type == "Purchase" and self.bill_id:
        #     purchase_doc = frappe.get_doc("Purchase", self.bill_id)
        #     payment_amount = self.total_credit
        #     if payment_amount > purchase_doc.outstanding_amount:
        #         frappe.throw("Payment amount cannot exceed outstanding amount")
        #         purchase_doc.outstanding_amount -= payment_amount
        #         if purchase_doc.outstanding_amount == 0:
        #             purchase_doc.payment_status = "Paid"
        #         else:
        #             purchase_doc.payment_status = "Partially Paid"
        #         purchase_doc.save()
        #         self.outstanding_amount = purchase_doc.outstanding_amount


            
        if self.payment_type == "Sales" and self.bill_id:
            bank_doc.bank_balance += self.total_amount
            bank_doc.save()
        
            sales_doc = frappe.get_doc("Sales", self.bill_id)
            if sales_doc.docstatus == 0:
                sales_doc.payment_status = "Paid"
                sales_doc.save()
                sales_doc.submit()
                frappe.msgprint("Your Payment is Completed")
                

    def on_cancel(self):
        company_doc = frappe.get_doc("Company", self.company)

        if company_doc.bank_account:
            bank_doc = frappe.get_doc("Bank Account", company_doc.bank_account)
            bank_doc.bank_balance += self.total_amount
            bank_doc.save()

        if self.payment_type == "Purchase" and self.bill_id:

            purchase_doc = frappe.get_doc("Purchase", self.bill_id)

            if purchase_doc.docstatus == 1:
                purchase_doc.cancel()
                purchase_doc.db_set("payment_status", "Unpaid")

        if self.payment_type == "Sales" and self.bill_id:

            purchase_doc = frappe.get_doc("Sales", self.bill_id)

            if purchase_doc.docstatus == 1:
                purchase_doc.cancel()
                purchase_doc.db_set("payment_status", "Unpaid")

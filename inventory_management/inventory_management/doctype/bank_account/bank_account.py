# Copyright (c) 2026, Tarchana and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BankAccount(Document):
	def validate(self):
		if not (self.account_number.isdigit() or len(self.account_number) == 11):
			frappe.throw("Give a valid Account Number")

		if self.account_type == "Company":
			frappe.db.set_value(
            	"Company",
            	self.account_holder,
            	"bank_account",
            	self.name
        	)
			
		elif self.account_type == "Supplier":
			frappe.db.set_value(
            	"Supplier",
            	self.account_holder,
            	"bank_account",
            	self.name
        	)

		elif self.account_type == "Customer":
			frappe.db.set_value(
            	"Customer",
            	self.account_holder,
            	"bank_account",
            	self.name
        	)


# Copyright (c) 2026, Tarchana and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PurchaseItem(Document):
	def validate(self):
		if self.quantity <= 0:
			frappe.throw("Quantity must be greater than 0")

		self.amount = self.price * self.quantity


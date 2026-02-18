# Copyright (c) 2026, Tarchana and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Purchase(Document):
	def validate(self):
		self.outstanding_amount = self.total_amount
		self.payment_status = "Unpaid"

	def validate(self):
		if not self.item:
			frappe.throw("Atleast one item should be purchased")

	def on_submit(self):
		for row in self.item:
			existing = frappe.db.exists(
				"Stock",
				{
					"item": row.item,
					"warehouse": self.warehouse
				}
			) 
			if existing:
				doc = frappe.get_doc("Stock", existing)
				doc.quantity += row.quantity
				doc.save()

			else:
				frappe.get_doc({
				"doctype": "Stock",
				"item": row.item,
				"warehouse": self.warehouse,
				"quantity": row.quantity
				}).insert()

		if self.payment_status != "Paid":
			frappe.throw("Complete the payment")

		if self.payment_status == "Paid":
			self.stock_update()

	def stock_update(self):
		for row in self.item:
			last_stock = frappe.db.sql("""
				SELECT current_stock FROM `tabStock Ledger`
				WHERE item = %s AND warehouse = %s
				ORDER BY creation DESC
				LIMIT 1
				""", (row.item, self.warehouse))
		
			if last_stock:
				current_stock = last_stock[0][0]

			else:
				current_stock = 0

			new_stock = current_stock + row.quantity

			frappe.get_doc({
				"doctype" : "Stock Ledger",
				"company" : self.company,
				"item" : row.item,
				"warehouse" : self.warehouse,
				"voucher_type" : "Purchase",
				"voucher": self.name,
				"qty_change": row.quantity,
				"current_stock": new_stock,
				"status": "Purchased"
			}).insert()

	def on_cancel(self):
		for row in self.item:
			last_stock = frappe.db.sql("""
				SELECT current_stock FROM `tabStock Ledger`
				WHERE item = %s AND warehouse = %s
				ORDER BY creation DESC
				LIMIT 1
				""", (row.item, self.warehouse))
		
			if last_stock:
				current_stock = last_stock[0][0]

			else:
				current_stock = 0

			new_stock = current_stock - row.quantity

			frappe.get_doc({
				"doctype" : "Stock Ledger",
				"company" : self.company,
				"item" : row.item,
				"warehouse" : self.warehouse,
				"voucher_type" : "Purchase",
				"voucher": self.name,
				"qty_change": -row.quantity,
				"current_stock": new_stock,
				"status": "Purchase Cancelled"
			}).insert()

	
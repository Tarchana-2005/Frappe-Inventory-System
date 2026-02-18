# Copyright (c) 2026, Tarchana and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Sales(Document):
	def validate(self):
		if not self.item:
			frappe.throw("Atleast one item should be selected for a sale")

		for row in self.item:
			current_stock = frappe.db.get_value("Stock Ledger", {
				'item':row.item,
				'warehouse':self.warehouse
			}, "current_stock", order_by="creation desc") or 0

			if current_stock < row.quantity:
				frappe.throw(f"The {row.item} has only stock = {current_stock}")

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
				doc.quantity -= row.quantity
				doc.save()

			else:
				frappe.get_doc({
					"doctype": "Stock",
					"item": row.item,
					"warehouse": self.warehouse,
					"quantity": -row.quantity
				}).insert()

		self.update_stock()

	def update_stock(self):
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
				"voucher_type" : "Sales",
				"voucher": self.name,
				"qty_change": -row.quantity,
				"current_stock": new_stock,
				"status": "Sold"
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

			new_stock = current_stock + row.quantity

			frappe.get_doc({
				"doctype" : "Stock Ledger",
				"company" : self.company,
				"item" : row.item,
				"warehouse" : self.warehouse,
				"voucher_type" : "Sales",
				"voucher": self.name,
				"qty_change": +row.quantity,
				"current_stock": new_stock,
				"status": "Sales Cancelled"
			}).insert()


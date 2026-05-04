from __future__ import annotations

import frappe


DEMO_COMPANY = "Yummy Foods"
DEMO_CUSTOMERS = (
	{
		"customer_name": "Sunset Bistro",
		"customer_group": "Commercial",
		"territory": "Mexico",
	},
	{
		"customer_name": "CityMart Retail",
		"customer_group": "Commercial",
		"territory": "Mexico",
	},
	{
		"customer_name": "Green Basket Market",
		"customer_group": "Commercial",
		"territory": "Mexico",
	},
	{
		"customer_name": "Pacific Gourmet Imports",
		"customer_group": "Commercial",
		"territory": "Rest Of The World",
	},
)
DEMO_SUPPLIERS = (
	{"supplier_name": "Fresh Farms Produce", "supplier_group": "Raw Material"},
	{"supplier_name": "Spice Route Traders", "supplier_group": "Distributor"},
	{"supplier_name": "Packaging Works MX", "supplier_group": "Hardware"},
)
DEMO_ITEMS = (
	{
		"item_code": "HF-TORTILLA-001",
		"item_name": "Corn Tortilla Pack",
		"item_group": "Products",
		"stock_uom": "Nos",
		"is_stock_item": 1,
		"standard_rate": 38,
	},
	{
		"item_code": "HF-SALSA-001",
		"item_name": "Roasted Salsa Jar",
		"item_group": "Products",
		"stock_uom": "Nos",
		"is_stock_item": 1,
		"standard_rate": 52,
	},
	{
		"item_code": "HF-GUAC-001",
		"item_name": "Fresh Guacamole Tub",
		"item_group": "Products",
		"stock_uom": "Nos",
		"is_stock_item": 1,
		"standard_rate": 68,
	},
)
DEMO_LEADS = (
	{
		"lead_name": "Maria Ortega",
		"email_id": "maria.ortega@example.com",
		"mobile_no": "+52 55 1000 0001",
		"company_name": "Mercado Central",
		"territory": "Mexico",
		"status": "Lead",
	},
	{
		"lead_name": "Daniel Ruiz",
		"email_id": "daniel.ruiz@example.com",
		"mobile_no": "+52 55 1000 0002",
		"company_name": "Cafe Luna",
		"territory": "Mexico",
		"status": "Interested",
	},
)


def seed_demo_data() -> None:
	"""Create a small but connected ERPNext data set for visible modules."""
	if not frappe.db.exists("Company", DEMO_COMPANY):
		frappe.throw(f"Company '{DEMO_COMPANY}' was not found")

	_ensure_inventory_account(DEMO_COMPANY)
	currency = frappe.db.get_value("Company", DEMO_COMPANY, "default_currency")
	store_warehouse = _get_company_warehouse(DEMO_COMPANY, "Stores")
	finished_goods_warehouse = _get_company_warehouse(DEMO_COMPANY, "Finished Goods")
	selling_price_list = _ensure_price_list("Helix Demo Selling", currency, selling=1)
	buying_price_list = _ensure_price_list("Helix Demo Buying", currency, buying=1)

	for customer in DEMO_CUSTOMERS:
		_ensure_customer(customer)

	for supplier in DEMO_SUPPLIERS:
		_ensure_supplier(supplier)

	for item in DEMO_ITEMS:
		_ensure_item(item)
		_ensure_item_price(item["item_code"], selling_price_list, item["standard_rate"] * 1.55)
		_ensure_item_price(item["item_code"], buying_price_list, item["standard_rate"])

	for lead in DEMO_LEADS:
		_ensure_lead(lead)

	_create_converted_opportunities()
	_create_opening_stock_entry(finished_goods_warehouse)
	_create_material_request(store_warehouse)
	_create_purchase_order(buying_price_list, store_warehouse)
	_create_opportunity()
	_create_quotation(selling_price_list)
	_create_sales_order(selling_price_list, store_warehouse)
	_create_sales_order_trend_data(selling_price_list, store_warehouse)
	_create_purchase_order_trend_data(buying_price_list, store_warehouse)

	frappe.db.commit()
	frappe.clear_cache()


def _get_company_warehouse(company: str, prefix: str) -> str:
	warehouse = frappe.db.get_value(
		"Warehouse",
		{"company": company, "warehouse_name": prefix},
		"name",
	)
	if not warehouse:
		frappe.throw(f"Warehouse starting with '{prefix}' was not found for {company}")
	return warehouse


def _ensure_inventory_account(company: str) -> str:
	existing = frappe.db.get_value("Company", company, "default_inventory_account")
	if existing:
		return existing

	account = frappe.db.get_value(
		"Account",
		{
			"company": company,
			"is_group": 0,
			"root_type": "Asset",
			"account_name": ("like", "MERCANCIAS%"),
		},
		"name",
	)
	if not account:
		account = frappe.db.get_value(
			"Account",
			{
				"company": company,
				"is_group": 0,
				"root_type": "Asset",
				"account_type": ("not in", ("Receivable", "Cash", "Bank", "Fixed Asset", "Accumulated Depreciation")),
			},
			"name",
		)

	if not account:
		frappe.throw(f"Could not determine a default inventory account for {company}")

	frappe.db.set_value("Company", company, "default_inventory_account", account, update_modified=False)
	return account


def _ensure_price_list(price_list_name: str, currency: str, buying: int = 0, selling: int = 0) -> str:
	if frappe.db.exists("Price List", price_list_name):
		return price_list_name

	doc = frappe.get_doc(
		{
			"doctype": "Price List",
			"price_list_name": price_list_name,
			"enabled": 1,
			"currency": currency,
			"buying": buying,
			"selling": selling,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_customer(data: dict) -> str:
	if frappe.db.exists("Customer", data["customer_name"]):
		return data["customer_name"]

	doc = frappe.get_doc({"doctype": "Customer", **data})
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_supplier(data: dict) -> str:
	if frappe.db.exists("Supplier", data["supplier_name"]):
		return data["supplier_name"]

	doc = frappe.get_doc({"doctype": "Supplier", **data})
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_item(data: dict) -> str:
	if frappe.db.exists("Item", data["item_code"]):
		return data["item_code"]

	doc = frappe.get_doc({"doctype": "Item", **data})
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_item_price(item_code: str, price_list: str, rate: float) -> str:
	existing = frappe.db.get_value("Item Price", {"item_code": item_code, "price_list": price_list}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Item Price",
			"item_code": item_code,
			"price_list": price_list,
			"price_list_rate": rate,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_lead(data: dict) -> str:
	if frappe.db.exists("Lead", {"email_id": data["email_id"]}):
		return frappe.db.get_value("Lead", {"email_id": data["email_id"]}, "name")

	doc = frappe.get_doc({"doctype": "Lead", **data})
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_opening_stock_entry(target_warehouse: str) -> str:
	existing = frappe.db.get_value("Stock Entry", {"stock_entry_type": "Material Receipt", "remarks": "Helix demo opening stock"}, "name")
	if existing:
		if frappe.db.get_value("Stock Entry", existing, "docstatus") == 0:
			frappe.get_doc("Stock Entry", existing).submit()
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"company": DEMO_COMPANY,
			"stock_entry_type": "Material Receipt",
			"to_warehouse": target_warehouse,
			"remarks": "Helix demo opening stock",
			"items": [
				{
					"item_code": "HF-TORTILLA-001",
					"qty": 120,
					"t_warehouse": target_warehouse,
					"basic_rate": 38,
				},
				{
					"item_code": "HF-SALSA-001",
					"qty": 80,
					"t_warehouse": target_warehouse,
					"basic_rate": 52,
				},
				{
					"item_code": "HF-GUAC-001",
					"qty": 60,
					"t_warehouse": target_warehouse,
					"basic_rate": 68,
				},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	doc.submit()
	return doc.name


def _create_material_request(target_warehouse: str) -> str:
	existing = frappe.db.get_value("Material Request", {"transaction_date": frappe.utils.today(), "company": DEMO_COMPANY, "material_request_type": "Purchase", "title": "Helix Demo Restock Request"}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Material Request",
			"company": DEMO_COMPANY,
			"material_request_type": "Purchase",
			"transaction_date": frappe.utils.today(),
			"schedule_date": frappe.utils.add_days(frappe.utils.today(), 3),
			"title": "Helix Demo Restock Request",
			"set_warehouse": target_warehouse,
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 150, "schedule_date": frappe.utils.add_days(frappe.utils.today(), 3), "warehouse": target_warehouse},
				{"item_code": "HF-SALSA-001", "qty": 90, "schedule_date": frappe.utils.add_days(frappe.utils.today(), 3), "warehouse": target_warehouse},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_purchase_order(buying_price_list: str, target_warehouse: str) -> str:
	supplier = "Fresh Farms Produce"
	existing = frappe.db.get_value("Purchase Order", {"supplier": supplier, "company": DEMO_COMPANY, "title": "Helix Demo Purchase Order"}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Purchase Order",
			"company": DEMO_COMPANY,
			"supplier": supplier,
			"schedule_date": frappe.utils.add_days(frappe.utils.today(), 5),
			"title": "Helix Demo Purchase Order",
			"buying_price_list": buying_price_list,
			"set_warehouse": target_warehouse,
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 150, "rate": 38, "schedule_date": frappe.utils.add_days(frappe.utils.today(), 5), "warehouse": target_warehouse},
				{"item_code": "HF-SALSA-001", "qty": 90, "rate": 52, "schedule_date": frappe.utils.add_days(frappe.utils.today(), 5), "warehouse": target_warehouse},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_opportunity() -> str:
	customer = "CityMart Retail"
	existing = frappe.db.get_value("Opportunity", {"party_name": customer, "opportunity_from": "Customer"}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Opportunity",
			"opportunity_from": "Customer",
			"party_name": customer,
			"status": "Open",
			"opportunity_type": "Sales",
			"source": "Campaign",
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 40, "uom": "Nos", "rate": 58.9},
				{"item_code": "HF-GUAC-001", "qty": 20, "uom": "Nos", "rate": 105.4},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_converted_opportunities() -> None:
	opportunities = (
		{
			"party_name": "CityMart Retail",
			"title": "Helix Converted Opportunity Mexico",
			"territory": "Mexico",
			"opportunity_amount": 18500,
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 120, "uom": "Nos", "rate": 58.9},
				{"item_code": "HF-SALSA-001", "qty": 70, "uom": "Nos", "rate": 80.6},
			],
		},
		{
			"party_name": "Pacific Gourmet Imports",
			"title": "Helix Converted Opportunity ROW",
			"territory": "Rest Of The World",
			"opportunity_amount": 26400,
			"items": [
				{"item_code": "HF-GUAC-001", "qty": 140, "uom": "Nos", "rate": 105.4},
				{"item_code": "HF-SALSA-001", "qty": 110, "uom": "Nos", "rate": 80.6},
			],
		},
	)

	for opportunity in opportunities:
		existing = frappe.db.get_value("Opportunity", {"title": opportunity["title"]}, "name")
		if existing:
			continue

		doc = frappe.get_doc(
			{
				"doctype": "Opportunity",
				"opportunity_from": "Customer",
				"party_name": opportunity["party_name"],
				"status": "Converted",
				"opportunity_type": "Sales",
				"source": "Campaign",
				"company": DEMO_COMPANY,
				"territory": opportunity["territory"],
				"opportunity_amount": opportunity["opportunity_amount"],
				"title": opportunity["title"],
				"items": opportunity["items"],
			}
		)
		doc.insert(ignore_permissions=True)


def _create_quotation(selling_price_list: str) -> str:
	customer = "CityMart Retail"
	existing = frappe.db.get_value("Quotation", {"party_name": customer, "company": DEMO_COMPANY, "order_type": "Sales"}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Quotation",
			"quotation_to": "Customer",
			"party_name": customer,
			"company": DEMO_COMPANY,
			"transaction_date": frappe.utils.today(),
			"valid_till": frappe.utils.add_days(frappe.utils.today(), 14),
			"order_type": "Sales",
			"selling_price_list": selling_price_list,
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 40, "rate": 58.9},
				{"item_code": "HF-GUAC-001", "qty": 20, "rate": 105.4},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_sales_order(selling_price_list: str, target_warehouse: str) -> str:
	customer = "Sunset Bistro"
	existing = frappe.db.get_value("Sales Order", {"customer": customer, "company": DEMO_COMPANY, "po_no": "HELIX-DEMO-SO"}, "name")
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Sales Order",
			"customer": customer,
			"company": DEMO_COMPANY,
			"transaction_date": frappe.utils.today(),
			"delivery_date": frappe.utils.add_days(frappe.utils.today(), 2),
			"po_no": "HELIX-DEMO-SO",
			"selling_price_list": selling_price_list,
			"set_warehouse": target_warehouse,
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 25, "rate": 58.9, "delivery_date": frappe.utils.add_days(frappe.utils.today(), 2), "warehouse": target_warehouse},
				{"item_code": "HF-SALSA-001", "qty": 12, "rate": 80.6, "delivery_date": frappe.utils.add_days(frappe.utils.today(), 2), "warehouse": target_warehouse},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _create_sales_order_trend_data(selling_price_list: str, target_warehouse: str) -> None:
	orders = (
		{
			"customer": "Sunset Bistro",
			"po_no": "HELIX-TREND-SO-2026-01",
			"transaction_date": "2026-01-18",
			"delivery_date": "2026-01-22",
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 18, "rate": 58.9},
				{"item_code": "HF-SALSA-001", "qty": 10, "rate": 80.6},
			],
		},
		{
			"customer": "CityMart Retail",
			"po_no": "HELIX-TREND-SO-2026-03",
			"transaction_date": "2026-03-10",
			"delivery_date": "2026-03-14",
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 30, "rate": 58.9},
				{"item_code": "HF-GUAC-001", "qty": 14, "rate": 105.4},
			],
		},
		{
			"customer": "Green Basket Market",
			"po_no": "HELIX-TREND-SO-2026-05",
			"transaction_date": "2026-05-02",
			"delivery_date": "2026-05-06",
			"items": [
				{"item_code": "HF-SALSA-001", "qty": 22, "rate": 80.6},
				{"item_code": "HF-GUAC-001", "qty": 16, "rate": 105.4},
			],
		},
	)

	for order in orders:
		existing = frappe.db.get_value("Sales Order", {"po_no": order["po_no"]}, "name")
		if existing:
			if frappe.db.get_value("Sales Order", existing, "docstatus") == 0:
				frappe.get_doc("Sales Order", existing).submit()
			continue

		doc = frappe.get_doc(
			{
				"doctype": "Sales Order",
				"customer": order["customer"],
				"company": DEMO_COMPANY,
				"transaction_date": order["transaction_date"],
				"delivery_date": order["delivery_date"],
				"po_no": order["po_no"],
				"selling_price_list": selling_price_list,
				"set_warehouse": target_warehouse,
				"items": [
					{
						**item,
						"delivery_date": order["delivery_date"],
						"warehouse": target_warehouse,
					}
					for item in order["items"]
				],
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()


def _create_purchase_order_trend_data(buying_price_list: str, target_warehouse: str) -> None:
	orders = (
		{
			"supplier": "Fresh Farms Produce",
			"title": "Helix Trend Purchase Order 2026-01",
			"transaction_date": "2026-01-12",
			"schedule_date": "2026-01-17",
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 120, "rate": 38},
				{"item_code": "HF-SALSA-001", "qty": 60, "rate": 52},
			],
		},
		{
			"supplier": "Spice Route Traders",
			"title": "Helix Trend Purchase Order 2026-03",
			"transaction_date": "2026-03-08",
			"schedule_date": "2026-03-13",
			"items": [
				{"item_code": "HF-SALSA-001", "qty": 85, "rate": 52},
				{"item_code": "HF-GUAC-001", "qty": 50, "rate": 68},
			],
		},
		{
			"supplier": "Packaging Works MX",
			"title": "Helix Trend Purchase Order 2026-05",
			"transaction_date": "2026-05-01",
			"schedule_date": "2026-05-07",
			"items": [
				{"item_code": "HF-TORTILLA-001", "qty": 140, "rate": 38},
				{"item_code": "HF-GUAC-001", "qty": 75, "rate": 68},
			],
		},
	)

	for order in orders:
		existing = frappe.db.get_value("Purchase Order", {"title": order["title"]}, "name")
		if existing:
			if frappe.db.get_value("Purchase Order", existing, "docstatus") == 0:
				frappe.get_doc("Purchase Order", existing).submit()
			continue

		doc = frappe.get_doc(
			{
				"doctype": "Purchase Order",
				"company": DEMO_COMPANY,
				"supplier": order["supplier"],
				"title": order["title"],
				"transaction_date": order["transaction_date"],
				"schedule_date": order["schedule_date"],
				"buying_price_list": buying_price_list,
				"set_warehouse": target_warehouse,
				"items": [
					{
						**item,
						"schedule_date": order["schedule_date"],
						"warehouse": target_warehouse,
					}
					for item in order["items"]
				],
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()

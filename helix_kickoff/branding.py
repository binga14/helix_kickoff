from __future__ import annotations

import frappe


APP_NAME = "Helix"
BRAND_HTML = (
	"<img src='/assets/helix_kickoff/images/helix-logo-h.png' "
	"alt='Helix' style='max-height: 40px; width: auto;'>"
)

WORKSPACE_BRANDING = {
	"ERPNext Settings": {"label": "Helix Settings", "title": "Helix Settings"},
	"ERPNext Integrations": {"label": "Helix Integrations", "title": "Helix Integrations"},
}


def apply_branding() -> None:
	"""Update visible branding records without changing app internals."""
	_set_single_value("System Settings", "app_name", APP_NAME)
	_set_single_value("Website Settings", "app_name", APP_NAME)
	_set_single_value("Website Settings", "brand_html", BRAND_HTML)

	for workspace, values in WORKSPACE_BRANDING.items():
		if not frappe.db.exists("Workspace", workspace):
			continue

		current = frappe.db.get_value("Workspace", workspace, ["label", "title"], as_dict=True) or {}
		updates = {field: value for field, value in values.items() if current.get(field) != value}
		if updates:
			frappe.db.set_value("Workspace", workspace, updates, update_modified=False)

	frappe.clear_cache()


def _set_single_value(doctype: str, fieldname: str, value: str) -> None:
	current = frappe.db.get_single_value(doctype, fieldname)
	if current != value:
		frappe.db.set_single_value(doctype, fieldname, value, update_modified=False)

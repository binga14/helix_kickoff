import frappe
from frappe.utils.password import update_password


def apply_default_users_and_roles():
    create_owner_role_profile()
    create_default_system_user()
    frappe.db.commit()


def create_owner_role_profile():
    if frappe.db.exists("Role Profile", "owner"):
        return

    doc = frappe.get_doc({
        "doctype": "Role Profile",
        "role_profile": "owner",
        "roles": [
            {"role": "Sales Manager"},
            {"role": "Accounts Manager"},
            {"role": "Purchase Manager"},
            {"role": "Stock Manager"},
            {"role": "Manufacturing Manager"},
        ],
    })
    doc.insert(ignore_permissions=True)


def create_default_system_user():
    email = "shuhat2023@gmail.com"

    if not frappe.db.exists("User", email):
        user = frappe.get_doc({
            "doctype": "User",
            "email": email,
            "first_name": "Shuhat",
            "enabled": 1,
            "send_welcome_email": 0,
            "roles": [
                {"role": "System Manager"},
            ],
        })
        user.insert(ignore_permissions=True)

    update_password(email, "QQpp1212@@")
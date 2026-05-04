app_name = "helix_kickoff"
app_title = "Helix"
app_publisher = "Helix"
app_description = "Prepare the ERP for Helix setup"
app_email = "shuhat2023@gmail.com"
app_license = "MIT"

app_include_css = "/assets/helix_kickoff/css/helix.css"
web_include_css = "/assets/helix_kickoff/css/helix.css"
app_include_js = "/assets/helix_kickoff/js/helix.js"

website_context = {
    "favicon": "/assets/helix_kickoff/images/favicon.png",
    "splash_image": "/assets/helix_kickoff/images/helix-logo-h.png",
}

after_install = [
    "helix_kickoff.branding.apply_branding",
    "helix_kickoff.module_visibility.apply_module_visibility",
    "helix_kickoff.install.apply_default_users_and_roles",
    "helix_kickoff.seed.seed_demo_data",
]

after_migrate = [
    "helix_kickoff.branding.apply_branding",
    "helix_kickoff.module_visibility.apply_module_visibility",
    "helix_kickoff.install.apply_default_users_and_roles",
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/helix_kickoff/css/helix_kickoff.css"
# app_include_js = "/assets/helix_kickoff/js/helix_kickoff.js"

# include js, css files in header of web template
# web_include_css = "/assets/helix_kickoff/css/helix_kickoff.css"
# web_include_js = "/assets/helix_kickoff/js/helix_kickoff.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "helix_kickoff/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "helix_kickoff.utils.jinja_methods",
# 	"filters": "helix_kickoff.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "helix_kickoff.install.before_install"
# Uninstallation
# ------------

# before_uninstall = "helix_kickoff.uninstall.before_uninstall"
# after_uninstall = "helix_kickoff.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "helix_kickoff.utils.before_app_install"
# after_app_install = "helix_kickoff.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "helix_kickoff.utils.before_app_uninstall"
# after_app_uninstall = "helix_kickoff.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "helix_kickoff.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"helix_kickoff.tasks.all"
# 	],
# 	"daily": [
# 		"helix_kickoff.tasks.daily"
# 	],
# 	"hourly": [
# 		"helix_kickoff.tasks.hourly"
# 	],
# 	"weekly": [
# 		"helix_kickoff.tasks.weekly"
# 	],
# 	"monthly": [
# 		"helix_kickoff.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "helix_kickoff.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "helix_kickoff.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "helix_kickoff.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["helix_kickoff.utils.before_request"]
# after_request = ["helix_kickoff.utils.after_request"]

# Job Events
# ----------
# before_job = ["helix_kickoff.utils.before_job"]
# after_job = ["helix_kickoff.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"helix_kickoff.auth.validate"
# ]

# helix_kickoff

This guide outlines the steps required to prepare your ERPNext instance for the **Helix** setup by configuring module visibility and migrating the site.

## 🚀 Getting Started

To ensure a clean environment for Helix, you must disable conflicting or unnecessary modules within your ERPNext configuration.

### 1. Configuration
Identify the modules you want to disable and add them to the `HIDDEN_MODULES` list. 

> [!IMPORTANT]
> Use the exact module names as listed in `erpnext/modules.txt`.

### 2. Deployment
Run the migration command to apply the changes to your specific site immediately:

```bash
bench --site [your-site-name] migrate
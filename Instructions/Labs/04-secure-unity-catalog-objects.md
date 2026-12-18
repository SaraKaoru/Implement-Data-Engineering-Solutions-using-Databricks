---
lab:
  index: 04
  title: Secure Unity Catalog objects
  module: Secure Unity Catalog objects
  notebook: https://github.com/SaraKaoru/Implement-Data-Engineering-Solutions-using-Databricks/blob/main/Allfiles/04-secure-unity-catalog-objects.ipynb
  description: In this lab, you secure Unity Catalog objects in Databricks by granting fine-grained access control to a Databricks group, applying row filters to restrict customer data by region, and masking PII email addresses using column mask functions. You also create a Databricks-backed secret scope and retrieve secrets securely inside a notebook, so sensitive credentials are never exposed in code.
  duration: 45 minutes
  level: 300
  islab: true
  primarytopics:
    - Databricks
---

# Lab 04: Secure Unity Catalog Objects

## Scenario

You are a data engineer at **NorthMart Retail**, a national supermarket chain operating across four regions: North, South, East, and West. Your team manages a centralized data platform in Databricks, containing customer data, loyalty programme records, and regional sales transactions.

The security team has raised several concerns:

- Regional analysts should only see data for their own region — not other regions' customer records.
- Customer email addresses are personally identifiable information (PII) and must be masked for most users.
- A third-party loyalty platform requires an API key to integrate — that key must never be stored in notebooks or code.

In this lab, you address all three concerns by implementing **access control**, **row filtering**, **column masking**, and **Databricks-backed secrets** in Databricks Unity Catalog.

## Objectives

By the end of this lab, you will have:

- Granted and verified schema-level permissions to a Databricks group using SQL.
- Applied a row filter function to restrict customer records by region.
- Applied a column mask to protect PII email data.
- Created a secret in a Databricks-backed secret scope.
- Created a Databricks-backed secret scope.
- Retrieved a secret securely inside a notebook.

This lab should take approximately **35–40 minutes** to complete.

---

## 🤖 Use Genie Code throughout this lab

You are **expected and encouraged** to use the **Genie Code** at all times during this lab. Every exercise cell in the notebook includes a suggested prompt you can paste directly into Genie Code panel.

To open Genie Code, select the ![assistant-icon](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg) on the right side of any notebook cell, or press the keyboard shortcut shown in the toolbar.

> 💡 **Tip:** Do not just copy and paste Genie Code's output blindly. Read it, understand it, and adapt it to the task requirements. Genie Code is a tool to accelerate your thinking, not replace it.

---

## Prerequisites

Before starting this lab, ensure you have:

- A **Databricks workspace** with Unity Catalog enabled.
- An active **Unity Catalog metastore** attached to the workspace.
- The **CREATE CATALOG** privilege on the metastore.
- A Databricks workspace where you can create a secret scope.
- Familiarity with basic SQL (CREATE TABLE, SELECT, GRANT).

---

## Import the lab notebook

1. In your Databricks workspace, select **Workspace** in the left sidebar.
2. Navigate to or create a folder where you want to store this lab.
3. Select the **⋮** (kebab) menu next to the folder, then select **Import**.
4. Choose **URL**, enter the following URL, and select **Import**:
   `https://raw.githubusercontent.com/SaraKaoru/Implement-Data-Engineering-Solutions-using-Databricks/refs/heads/main/Allfiles/04-secure-unity-catalog-objects.ipynb`
5. Open the imported notebook and, in the compute selector at the top, choose **Serverless** compute.

---

## Before you open the notebook: Create the `retail-analysts` group

Exercise 1 grants Unity Catalog privileges to the `retail-analysts` group. The group must be an **account-level Databricks group**; legacy workspace-local groups are not compatible with Unity Catalog grants.

You need to be an account admin or workspace admin to create the group. Use one of the following methods.

> **Free Edition note:** Databricks Free Edition has no access to the Account Console or account-level APIs. Therefore, `https://accounts.cloud.databricks.com` may redirect you back to the workspace even when you are the owner/admin of your Free Edition workspace. Use **Option B** below.

### Option A: Account Console (account admins only)

1. Open the Databricks **Account Console** https://accounts.cloud.databricks.com/.
2. In the sidebar, select **User management** → **Groups**.
3. Select **Add group**, enter `retail-analysts`, and select **Confirm**.
4. When prompted, add your own user account as a member of the group.
5. If the group is not already assigned to this workspace, open **Workspaces**, select the workspace, open **Permissions**, select **Add permissions**, and assign `retail-analysts` to the workspace.

### Option B: Workspace admin settings (use this for Free Edition)

1. In the Databricks workspace, select **your username** (top right) → **Settings**.
2. Select **Identity and access** → next to **Groups**, select **Manage**.
3. Select **Add Group** → **Add new**, enter `retail-analysts`, select the required entitlements, and select **Add**.
4. Open the group, select **Members**, and add your own user account as a member, if your account has permission to manage the group.

If `retail-analysts` does not appear immediately in the group list, clear the search filter and refresh the page.

If the UI only lets you create a **workspace-local group**, that group cannot be used for Unity Catalog grants. In that case, Free Edition cannot run this group-based exercise as written; use an account-level group supplied by an administrator or change the exercise to grant the individual user instead.

> ℹ️ This group represents the regional analyst team at NorthMart Retail. You will grant it access to the lab schema in Exercise 1. Do not run `CREATE GROUP` in the notebook to create a workspace-local group; use the Account Console or workspace admin settings instead.

---

## Before Exercise 4: Create a Databricks-backed secret scope

Exercise 4 retrieves a secret at runtime. In the native Databricks version, use a Databricks-backed secret scope for this lab; do not create a cloud-provider vault or place the value in notebook source.

> **Production note:** For production workloads, your organization may use a cloud secret manager integrated with Databricks. The notebook access pattern remains `dbutils.secrets.get()`.

### Step 1: Create the scope

From a local terminal with the Databricks CLI authenticated to this workspace, create a scope:

```bash
databricks secrets create-scope retail-secrets
```

### Step 2: Store the sample secret

Store the sample loyalty API key interactively so it is not written into shell history or notebook code:

```bash
databricks secrets put-secret retail-secrets loyalty-api-key
```

When prompted, enter a value such as `NORTHMART-LOYALTY-DEMO-2026-SECURE`. The value is redacted when retrieved in Databricks.

### Step 3: Verify the scope

```bash
databricks secrets list-scopes
databricks secrets list-secrets retail-secrets
```

The notebook can now retrieve the secret with:

```python
api_key = dbutils.secrets.get(scope="retail-secrets", key="loyalty-api-key")
```

> Never print the secret value or commit it to source control.

---

## Task 1.1 — Create the catalog, schema, and customers table

Before applying the security controls, create the Unity Catalog objects used in this lab:

- Catalog: `retail_catalog`
- Schema: `retail_catalog.security_lab`
- Table: `retail_catalog.security_lab.customers`

The customer source data is provided in [`Allfiles/data/customers.json`](../../Allfiles/data/customers.json). Import this JSON file and write the result as a managed Delta table. Do not define the customer rows directly in SQL.

The JSON file contains six records with these fields:

| Field | Type |
|---|---|
| `customer_id` | integer |
| `customer_name` | string |
| `email` | string |
| `region` | string |
| `total_spend` | double |
| `tier` | string |

> 🤖 Use Genie Code to help determine the commands needed to create the catalog and schema, read JSON, and write a managed Delta table. Leave the Task 1.1 notebook code cell blank and use it as your practice area.

**Expected result:** `retail_catalog.security_lab.customers` exists and contains 6 rows.

You are now ready to open the notebook and complete the exercises.

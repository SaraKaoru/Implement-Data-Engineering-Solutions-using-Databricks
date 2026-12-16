---
lab:
  index: 00
  title: Clean up your Databricks environment
  module: Clean up your Databricks environment
  description: Remove the catalogs, schemas, volumes, tables, and jobs created by the labs.
  duration: 5 minutes
  level: 100
  islab: false
---

# Clean up your Databricks environment

After completing the labs, remove the objects created for training so they do not consume storage or compute resources. This native Databricks cleanup does not delete a cloud resource group or the workspace itself.

## Remove lab data objects

Run only the statements for labs you have completed and no longer need:

```sql
-- Examples; confirm the catalog names in your workspace before running.
DROP CATALOG IF EXISTS trainer_demo CASCADE;
DROP CATALOG IF EXISTS edu_dev CASCADE;
DROP CATALOG IF EXISTS banking_lab CASCADE;
DROP CATALOG IF EXISTS telconnect_lab CASCADE;
```

For jobs, pipelines, clusters, volumes, and secret scopes created outside these catalogs, remove them from the Databricks UI or with the Databricks CLI after confirming they are no longer used.

> [!WARNING]
> `DROP CATALOG ... CASCADE` permanently deletes the catalog objects and managed data. Verify the catalog name and confirm that no other lab or user depends on it before running the command.

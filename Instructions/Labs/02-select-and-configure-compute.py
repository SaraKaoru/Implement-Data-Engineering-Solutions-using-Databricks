# Databricks notebook source
# MAGIC %md
# MAGIC ## Exercise 3: Install Libraries Notebook-Scoped
# MAGIC
# MAGIC At HealthBridge Analytics, different teams sometimes need different versions of the same library. Rather than creating a new cluster for every variation, you can install libraries **notebook-scoped** — they apply only to the current notebook session and do not affect other users or notebooks on the same compute resource.
# MAGIC
# MAGIC In this exercise, you install the `faker` library notebook-scoped and verify it works correctly.
# MAGIC
# MAGIC [faker](https://faker.readthedocs.io/) is a Python library that generates realistic fake data — such as names, addresses, phone numbers, dates, and more — for use in testing, prototyping, and seeding databases. It supports many locales and data categories, making it easy to produce large volumes of plausible synthetic data without using real personal information.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 3.1 — Install the `faker` library notebook-scoped
# MAGIC
# MAGIC Your team relies on `faker` to generate synthetic patient records for pipeline testing. Install it as a notebook-scoped library so the package is available to this notebook only and doesn't affect other users sharing the same compute.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Open Genie Code panel (click the ![assistant-icon](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg) icon on the cell) and use the prompt below to get started:
# MAGIC > *"How do I install a Python package notebook-scoped in Databricks using a magic command?"*
# MAGIC
# MAGIC **Hint:** Use a `%pip` magic command to install the package. Pinning an exact version (e.g., `faker==40.8.0`) is a good practice for reproducibility.

# COMMAND ----------

# TODO: Install faker==40.8.0 notebook-scoped
%pip install faker==40.8.0

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 3.2 — Verify the installation
# MAGIC
# MAGIC Before using `faker` in a real pipeline, confirm it was installed correctly by:
# MAGIC
# MAGIC 1. Importing the `Faker` class from the `faker` library.
# MAGIC 2. Creating a `Faker` instance.
# MAGIC 3. Printing a randomly generated **full name** and **date of birth**.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:**
# MAGIC > *"Show me a Python example of generating a random name and date of birth using the Faker library."*

# COMMAND ----------

from faker import Faker

fake = Faker()
print(f"Full name: {fake.name()}")
print(f"Date of birth: {fake.date_of_birth(minimum_age=18, maximum_age=90).isoformat()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 4: Generate and Analyze Synthetic Patient Data
# MAGIC
# MAGIC Now that `faker` is installed, put it to work. Your team needs a synthetic dataset of patient admission records to test a new data pipeline. The data must look realistic enough to validate transformations and aggregations, but must contain **no real patient information** to comply with HIPAA policies.
# MAGIC
# MAGIC In this exercise, you generate a synthetic dataset and run a basic analysis on it.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 4.1 — Generate a synthetic patient admissions DataFrame
# MAGIC
# MAGIC Use `faker` and the Spark session (`spark`) to create a **Spark DataFrame** with **100 synthetic patient admission records**. Each record must include:
# MAGIC
# MAGIC | Column | Description |
# MAGIC |---|---|
# MAGIC | `patient_id` | Integer, 1 to 100 |
# MAGIC | `full_name` | Randomly generated full name |
# MAGIC | `date_of_birth` | Random date between `1940-01-01` and `2005-12-31`, as a string |
# MAGIC | `admission_date` | Random date between `2023-01-01` and `2025-12-31`, as a string |
# MAGIC | `diagnosis_code` | One of: `I21`, `J18`, `E11`, `K80`, `N39` (randomly chosen) |
# MAGIC
# MAGIC Display the first 10 rows of the resulting DataFrame.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:**
# MAGIC > *"How do I generate a list of Python dictionaries using the Faker library, then create a PySpark DataFrame from that list?"*
# MAGIC >
# MAGIC > **Hint:** Use `faker.date_of_birth()` with `minimum_age` and `maximum_age` parameters, or `faker.date_between()` with `start_date` and `end_date`. Use `random.choice()` for the diagnosis code.

# COMMAND ----------

from datetime import date
import random
from faker import Faker

fake = Faker()
diagnosis_codes = ["I21", "J18", "E11", "K80", "N39"]
patient_admissions=[]
for i in range(100):
    patient_admissions.append({
        "patient_id": i+1,
        "full_name": fake.name(),
        "date_of_birth": fake.date_between(
            start_date=date(1940, 1, 1),
            end_date=date(2015, 12, 31)
        ).isoformat(),
        "admission_date": fake.date_between(
            start_date=date(2023, 1, 1),
            end_date=date(2025, 12, 31)
        ).isoformat(),
        "diagnosis_code": random.choice(diagnosis_codes)
    })
admissions_df = spark.createDataFrame(patient_admissions)
display(admissions_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 4.2 — Analyze admissions by diagnosis code
# MAGIC
# MAGIC The clinical informatics team wants to know which diagnosis codes appear most frequently in the admission data. Using the Spark DataFrame you created in Task 4.1:
# MAGIC
# MAGIC 1. Count the number of admissions per `diagnosis_code`.
# MAGIC 2. Order the results from **most to least** admissions.
# MAGIC 3. Display the result.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:**
# MAGIC > *"How do I group by a column, count occurrences, and sort the result in descending order using PySpark DataFrame API?"*

# COMMAND ----------

# TODO: Count admissions per diagnosis_code, ordered from most to least
display(admissions_df.groupBy("diagnosis_code").count().orderBy("count", ascending=False))
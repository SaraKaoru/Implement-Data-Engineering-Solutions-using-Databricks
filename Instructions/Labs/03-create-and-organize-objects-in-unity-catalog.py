# Databricks notebook source
# MAGIC %md
# MAGIC ## Exercise 1: Set Up the Catalog Structure
# MAGIC
# MAGIC You are a data engineer at **Lakeside University**, a mid-sized institution digitizing its academic operations. Your team is building a data platform in Azure Databricks and Unity Catalog to manage student records, course catalogues, and enrollment data.
# MAGIC
# MAGIC In this exercise, you create the top-level namespace structure: one `catalog` and three `schemas` following the **medallion architecture** naming pattern.
# MAGIC
# MAGIC Here's the full Unity Catalog structure you will create:
# MAGIC
# MAGIC ```txt
# MAGIC
# MAGIC Unity Catalog
# MAGIC └── edu_dev  [catalog]
# MAGIC     │   tags: environment=development | university=lakeside | data_classification=internal
# MAGIC     │
# MAGIC     ├── bronze  [schema]
# MAGIC     │   └── lab_files/  [managed volume]
# MAGIC     │       └── students.csv
# MAGIC     │
# MAGIC     ├── silver  [schema]
# MAGIC     │   ├── students  [table]
# MAGIC     │   │   ├── student_id       BIGINT  NOT NULL  ← PK
# MAGIC     │   │   ├── first_name       STRING
# MAGIC     │   │   ├── last_name        STRING
# MAGIC     │   │   ├── email            STRING
# MAGIC     │   │   ├── enrollment_year  INT
# MAGIC     │   │   ├── program          STRING
# MAGIC     │   │   └── phone_number     STRING  (added in Exercise 6)
# MAGIC     │   │
# MAGIC     │   ├── courses  [table]
# MAGIC     │   │   ├── course_id    BIGINT  NOT NULL  ← PK
# MAGIC     │   │   ├── course_name  STRING
# MAGIC     │   │   ├── department   STRING
# MAGIC     │   │   └── credits      INT
# MAGIC     │   │
# MAGIC     │   ├── enrollments  [table]
# MAGIC     │   │   ├── enrollment_id  BIGINT  NOT NULL  ← PK
# MAGIC     │   │   ├── student_id     BIGINT            → FK → students.student_id
# MAGIC     │   │   ├── course_id      BIGINT            → FK → courses.course_id
# MAGIC     │   │   ├── semester       STRING
# MAGIC     │   │   └── grade          DECIMAL(4,2)
# MAGIC     │   │
# MAGIC     │   ├── vw_student_enrollments  [view]
# MAGIC     │   │   └── joins students + courses + enrollments
# MAGIC     │   │
# MAGIC     │   └── get_grade_classification(grade)  [function]
# MAGIC     │       └── returns STRING  (A / B / C / D / F)
# MAGIC     │
# MAGIC     └── gold  [schema]
# MAGIC         └── vw_department_enrollment_stats  [materialized view]
# MAGIC             └── aggregates enrollments + courses
# MAGIC                 (department, total_enrollments, avg_grade, distinct_students)
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 1.1 — Create the development catalog
# MAGIC
# MAGIC Create a catalog called `edu_dev` with a descriptive comment. This catalog serves as the **development environment** for Lakeside University's data platform.
# MAGIC
# MAGIC **Naming convention reminders:**
# MAGIC - Use lowercase with underscores
# MAGIC - No periods, spaces, forward slashes, or control characters
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask Genie Code:
# MAGIC > *"How do I create a Unity Catalog catalog in Databricks SQL with a comment?"*
# MAGIC
# MAGIC **Hint:** Use the SQL command `CREATE CATALOG`.

# COMMAND ----------

catalog = spark.catalog.currentCatalog()

display(
    spark.sql(f"DESCRIBE CATALOG EXTENDED `{catalog}`")
)

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create the edu_dev catalog with a descriptive comment
# MAGIC CREATE CATALOG IF NOT EXISTS edu_dev;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 1.2 — Create medallion schemas
# MAGIC
# MAGIC Within the `edu_dev` catalog, create three schemas that implement the **medallion architecture**:
# MAGIC
# MAGIC | Schema | Purpose |
# MAGIC |--------|---------|
# MAGIC | `bronze` | Raw ingested data — unmodified source files |
# MAGIC | `silver` | Cleaned, validated, and enriched data |
# MAGIC | `gold` | Aggregated, analytics-ready data |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"Show me how to create multiple schemas in a Databricks Unity Catalog catalog using SQL."*
# MAGIC
# MAGIC **Hint:** Use `CREATE SCHEMA IF NOT EXISTS catalog.schema_name` for each schema.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create the bronze, silver, and gold schemas inside edu_dev
# MAGIC USE CATALOG edu_dev;
# MAGIC CREATE SCHEMA IF NOT EXISTS bronze;
# MAGIC CREATE SCHEMA IF NOT EXISTS silver;
# MAGIC CREATE SCHEMA IF NOT EXISTS gold;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 1.3 — Create a Volume
# MAGIC
# MAGIC Within the `bronze` schema, create a Volume named `lab_files` to store the three CSV files used in this lab.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"Show me how to create a managed volume in a Databricks schema using SQL."*
# MAGIC
# MAGIC **Hint:** Use the following syntax:
# MAGIC
# MAGIC ```sql
# MAGIC CREATE VOLUME IF NOT EXISTS catalog.schema_name.volume_name;
# MAGIC ```
# MAGIC
# MAGIC For this lab, create the Volume in `edu_dev.bronze`.
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE VOLUME IF NOT EXISTS edu_dev.bronze.lab_files;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 1.4 — Upload Source Files
# MAGIC
# MAGIC - Download CSV files from the GitHub repository.
# MAGIC   - [courses.csv](https://github.com/SaraKaoru/Implement-Data-Engineering-Solutions-using-Databricks/blob/main/Allfiles/data/courses.csv)
# MAGIC   - [enrollments.csv](https://github.com/SaraKaoru/Implement-Data-Engineering-Solutions-using-Databricks/blob/main/Allfiles/data/enrollments.csv)
# MAGIC   - [students.csv](https://github.com/SaraKaoru/Implement-Data-Engineering-Solutions-using-Databricks/blob/main/Allfiles/data/students.csv)
# MAGIC - Upload the files to the Unity Catalog Managed Volume.
# MAGIC - Verify the file paths before ingestion.Path should be as following:
# MAGIC   - /Volumes/edu_dev/bronze/lab_files/courses.csv
# MAGIC   - /Volumes/edu_dev/bronze/lab_files/enrollments.csv
# MAGIC   - /Volumes/edu_dev/bronze/lab_files/students.csv
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 2: Create Tables with Constraints
# MAGIC
# MAGIC With the catalog structure in place, create the core tables for Lakeside University's academic data in the `silver` schema. You'll define **primary key** and **foreign key** constraints to document the data model. Note that in Unity Catalog, these constraints are informational — they help optimize queries but do not enforce referential integrity at write time.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.1 — Create Students Table Using CTAS
# MAGIC
# MAGIC Create a managed Delta table named `edu_dev.silver.students` using CTAS (CREATE TABLE AS SELECT) from the students CSV file uploaded to a Unity Catalog Volume.
# MAGIC
# MAGIC The resulting table should contain the following columns:
# MAGIC
# MAGIC | Column | Type | Description |
# MAGIC |---|---|---|
# MAGIC | `student_id` | BIGINT | Unique student identifier (primary key) |
# MAGIC | `first_name` | STRING | Student's first name |
# MAGIC | `last_name` | STRING | Student's last name |
# MAGIC | `email` | STRING | University email address |
# MAGIC | `enrollment_year` | INT | Year the student enrolled |
# MAGIC | `program` | STRING | Degree program |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I create a managed Delta table using CTAS from a CSV file stored in a Unity Catalog Volume?"*
# MAGIC
# MAGIC **Hint:** The students CSV file is located at:
# MAGIC
# MAGIC `/Volumes/edu_dev/bronze/lab_files/students.csv`
# MAGIC
# MAGIC Use `CAST()` to ensure the appropriate data types and rename `major` to `program`.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create edu_dev.silver.students by CTAS
# MAGIC CREATE OR REPLACE TABLE edu_dev.silver.students AS
# MAGIC SELECT
# MAGIC     CAST(student_id AS BIGINT) AS student_id,
# MAGIC     first_name,
# MAGIC     last_name,
# MAGIC     email,
# MAGIC     CAST(enrollment_year AS INT) AS enrollment_year,
# MAGIC     major AS program
# MAGIC FROM read_files(
# MAGIC     '/Volumes/edu_dev/bronze/lab_files/students.csv',
# MAGIC     format => 'csv',
# MAGIC     header => true
# MAGIC );
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.2 — Verify the Students Table
# MAGIC
# MAGIC Verify that the `edu_dev.silver.students` table was created successfully and contains the expected number of records.
# MAGIC
# MAGIC Check whether the data was loaded correctly by comparing the actual row count with the number of records in the source CSV file.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How can I verify the number of records in a Delta table using SQL?"*
# MAGIC
# MAGIC **Expected Result:** The table should contain 10 student records.

# COMMAND ----------

# MAGIC %sql
# MAGIC --To do : SELECT count from the silver.students table
# MAGIC SELECT COUNT(1)
# MAGIC FROM edu_dev.silver.students;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.3 — Set student_id as NOT NULL
# MAGIC
# MAGIC Update the `student_id` column in `edu_dev.silver.students` to disallow NULL values.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I modify an existing Delta table column to disallow NULL values using Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ALTER COLUMN` and `SET NOT NULL`.

# COMMAND ----------

# MAGIC %sql
# MAGIC --To do : Add a NOT NULL constraint to the student_id column
# MAGIC ALTER TABLE edu_dev.silver.students
# MAGIC ALTER COLUMN student_id SET NOT NULL;
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.4 — Add a Primary Key Constraint
# MAGIC
# MAGIC Define `student_id` as the Primary Key of the `edu_dev.silver.students` table by adding a Primary Key constraint.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I add a Primary Key constraint to an existing Delta table using ALTER TABLE in Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ADD CONSTRAINT` to define the Primary Key on the `student_id` column.
# MAGIC
# MAGIC **Expected Result:** A Primary Key constraint named `students_pk` is added to the table.

# COMMAND ----------

# MAGIC %sql
# MAGIC BEGIN
# MAGIC   -- Check if the constraint already exists
# MAGIC   DECLARE pk_count INT DEFAULT 0;
# MAGIC
# MAGIC   SET pk_count = (
# MAGIC     SELECT COUNT(*)
# MAGIC     FROM edu_dev.information_schema.table_constraints
# MAGIC     WHERE table_catalog = 'edu_dev'
# MAGIC       AND table_schema = 'silver'
# MAGIC       AND table_name = 'students'
# MAGIC       AND constraint_name = 'students_pk'
# MAGIC   );
# MAGIC
# MAGIC   -- Drop it first if it exists
# MAGIC   IF pk_count > 0 THEN
# MAGIC     ALTER TABLE edu_dev.silver.students
# MAGIC     DROP CONSTRAINT students_pk;
# MAGIC   END IF;
# MAGIC
# MAGIC   ALTER TABLE edu_dev.silver.students
# MAGIC   ADD CONSTRAINT students_pk
# MAGIC   PRIMARY KEY (student_id);
# MAGIC END;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.5 — Create the `courses` table
# MAGIC
# MAGIC Create `edu_dev.silver.courses` using CTAS (CREATE TABLE AS SELECT) from the courses CSV file uploaded to a Unity Catalog Volume.
# MAGIC
# MAGIC | Column | Type | Description |
# MAGIC |--------|------|-------------|
# MAGIC | `course_id` | BIGINT | Unique course identifier (primary key) |
# MAGIC | `course_name` | STRING | Full name of the course |
# MAGIC | `department` | STRING | Academic department offering the course |
# MAGIC | `credits` | INT | Number of academic credits |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I create a managed Delta table using CTAS from a CSV file stored in a Unity Catalog Volume?"*

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create edu_dev.silver.courses by CTAS
# MAGIC CREATE OR REPLACE TABLE edu_dev.silver.courses AS
# MAGIC SELECT
# MAGIC     CAST(course_id AS BIGINT) AS course_id,
# MAGIC     course_name,
# MAGIC     department,
# MAGIC     CAST(credits AS INT) AS credits
# MAGIC FROM read_files(
# MAGIC     '/Volumes/edu_dev/bronze/lab_files/courses.csv',
# MAGIC     format => 'csv',
# MAGIC     header => true
# MAGIC );
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.6 — Verify the courses Table
# MAGIC
# MAGIC Verify that the `edu_dev.silver.courses` table was created successfully and contains the expected number of records.
# MAGIC
# MAGIC Check whether the data was loaded correctly by comparing the actual row count with the number of records in the source CSV file.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How can I verify the number of records in a Delta table using SQL?"*
# MAGIC
# MAGIC **Expected Result:** The table should contain 6 courses records.

# COMMAND ----------

# MAGIC %sql
# MAGIC select count(1) from edu_dev.silver.courses   

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.7 — Set course_id as NOT NULL
# MAGIC
# MAGIC Update the `course_id` column in `edu_dev.silver.courses` to disallow NULL values.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I modify an existing Delta table column to disallow NULL values using Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ALTER COLUMN` and `SET NOT NULL`.

# COMMAND ----------

# MAGIC %sql
# MAGIC --To do : Add a NOT NULL constraint to the course_id column
# MAGIC ALTER TABLE edu_dev.silver.courses
# MAGIC ALTER COLUMN course_id SET NOT NULL;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.8 — Add a Primary Key Constraint
# MAGIC
# MAGIC Define `course_id` as the Primary Key of the `edu_dev.silver.courses` table by adding a Primary Key constraint.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I add a Primary Key constraint to an existing Delta table using ALTER TABLE in Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ADD CONSTRAINT` to define the Primary Key on the `course_id` column.
# MAGIC
# MAGIC **Expected Result:** A Primary Key constraint named `course_pk` is added to the table.

# COMMAND ----------

# MAGIC %sql
# MAGIC BEGIN
# MAGIC   -- Check if the constraint already exists
# MAGIC   DECLARE pk_count INT DEFAULT 0;
# MAGIC
# MAGIC   SET pk_count = (
# MAGIC     SELECT COUNT(*)
# MAGIC     FROM edu_dev.information_schema.table_constraints
# MAGIC     WHERE table_catalog = 'edu_dev'
# MAGIC       AND table_schema = 'silver'
# MAGIC       AND table_name = 'courses'
# MAGIC       AND constraint_name = 'course_pk'
# MAGIC   );
# MAGIC
# MAGIC   -- Drop it first if it exists
# MAGIC   IF pk_count > 0 THEN
# MAGIC     ALTER TABLE edu_dev.silver.courses
# MAGIC     DROP CONSTRAINT course_pk;
# MAGIC   END IF;
# MAGIC
# MAGIC   ALTER TABLE edu_dev.silver.courses
# MAGIC   ADD CONSTRAINT course_pk
# MAGIC   PRIMARY KEY (course_id);
# MAGIC END;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.9 — Create the `enrollments` table using CTAS (CREATE TABLE AS SELECT) from the courses CSV file uploaded to a Unity Catalog Volume.
# MAGIC
# MAGIC Create `edu_dev.silver.enrollments` to record which students are enrolled in which courses. This table must reference both `students` and `courses` via foreign key constraints.
# MAGIC
# MAGIC | Column | Type | Description |
# MAGIC |--------|------|-------------|
# MAGIC | `enrollment_id` | BIGINT | Unique enrollment record (primary key) |
# MAGIC | `student_id` | BIGINT | References `students.student_id` |
# MAGIC | `course_id` | BIGINT | References `courses.course_id` |
# MAGIC | `semester` | STRING | Academic semester (e.g., `Spring 2023`) |
# MAGIC | `grade` | DECIMAL(4,2) | Numerical grade on a 0.0–10.0 scale |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I create a managed Delta table using CTAS from a CSV file stored in a Unity Catalog Volume?"*

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create edu_dev.silver.enrollments 
# MAGIC CREATE OR REPLACE TABLE edu_dev.silver.enrollments AS
# MAGIC SELECT
# MAGIC     CAST(enrollment_id AS BIGINT) AS enrollment_id,
# MAGIC     CAST(student_id AS BIGINT) AS student_id,
# MAGIC     CAST(course_id AS BIGINT) AS course_id,
# MAGIC     semester,
# MAGIC     CAST(grade AS DECIMAL(4,2)) AS grade
# MAGIC FROM read_files(
# MAGIC     '/Volumes/edu_dev/bronze/lab_files/enrollments.csv',
# MAGIC     format => 'csv',
# MAGIC     header => true
# MAGIC );

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.10 — Verify the enrollments Table
# MAGIC
# MAGIC Verify that the `edu_dev.silver.enrollments` table was created successfully and contains the expected number of records.
# MAGIC
# MAGIC Check whether the data was loaded correctly by comparing the actual row count with the number of records in the source CSV file.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How can I verify the number of records in a Delta table using SQL?"*
# MAGIC
# MAGIC **Expected Result:** The table should contain 15 enrollments records.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT count(1) FROM edu_dev.silver.enrollments;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.11 — Set enrollment_id as NOT NULL
# MAGIC
# MAGIC Update the `enrollment_id` column in `edu_dev.silver.enrollments` to disallow NULL values.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I modify an existing Delta table column to disallow NULL values using Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ALTER COLUMN` and `SET NOT NULL`.

# COMMAND ----------

# MAGIC %sql
# MAGIC ALTER TABLE edu_dev.silver.enrollments
# MAGIC ALTER COLUMN enrollment_id SET NOT NULL;
# MAGIC   

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 2.12 — Add a Primary Key Constraint
# MAGIC
# MAGIC Define `enrollment_id` as the Primary Key of the `edu_dev.silver.enrollments` table by adding a Primary Key constraint.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask: *"How do I add a Primary Key constraint to an existing Delta table using ALTER TABLE in Databricks SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE` with `ADD CONSTRAINT` to define the Primary Key on the `enrollment_id` column.
# MAGIC
# MAGIC **Expected Result:** A Primary Key constraint named `enrollment_pk` is added to the table.

# COMMAND ----------

# MAGIC %sql
# MAGIC BEGIN
# MAGIC   -- Check if the constraint already exists
# MAGIC   DECLARE pk_count INT DEFAULT 0;
# MAGIC
# MAGIC   SET pk_count = (
# MAGIC     SELECT COUNT(*)
# MAGIC     FROM edu_dev.information_schema.table_constraints
# MAGIC     WHERE table_catalog = 'edu_dev'
# MAGIC       AND table_schema = 'silver'
# MAGIC       AND table_name = 'enrollments'
# MAGIC       AND constraint_name = 'enrollment_pk'
# MAGIC   );
# MAGIC
# MAGIC   -- Drop it first if it exists
# MAGIC   IF pk_count > 0 THEN
# MAGIC     ALTER TABLE edu_dev.silver.enrollments
# MAGIC     DROP CONSTRAINT enrollment_pk;
# MAGIC   END IF;
# MAGIC
# MAGIC   ALTER TABLE edu_dev.silver.enrollments
# MAGIC   ADD CONSTRAINT enrollment_pk
# MAGIC   PRIMARY KEY (enrollment_id);
# MAGIC END;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 3: Create Views
# MAGIC
# MAGIC Views provide a virtual layer over your tables, simplifying access to joined data and pre-computing expensive aggregations. In this exercise, you create a **standard view** for combined enrollment records and a **materialized view** in the `gold` schema to serve the Lakeside University analytics team with pre-aggregated department statistics.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 3.1 — Create a standard view
# MAGIC
# MAGIC Create a view `edu_dev.silver.vw_student_enrollments` that presents a combined, human-readable view of student enrollment records. It should include:
# MAGIC
# MAGIC - Student full name (concatenate `first_name` and `last_name` with a space between them)
# MAGIC - Student `email`
# MAGIC - `course_name`
# MAGIC - `department`
# MAGIC - `semester`
# MAGIC - `grade`
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"Write a SQL view in Azure Databricks that joins three tables: students, courses, and enrollments"*
# MAGIC
# MAGIC **Hint:** Use `CONCAT(first_name, ' ', last_name)` or the `||` operator to combine names. You need to join all three silver tables.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create the edu_dev.silver.vw_student_enrollments view
# MAGIC -- Join students, courses, and enrollments; include full_name, email, course_name, department, semester, grade
# MAGIC CREATE  VIEW IF NOT EXISTS edu_dev.silver.vw_student_enrollments AS
# MAGIC SELECT
# MAGIC     CONCAT(first_name, ' ', last_name) AS full_name,
# MAGIC     s.email,
# MAGIC     c.course_name,
# MAGIC     c.department,
# MAGIC     e.semester,
# MAGIC     e.grade
# MAGIC FROM
# MAGIC     edu_dev.silver.enrollments AS e
# MAGIC     INNER JOIN edu_dev.silver.courses c
# MAGIC         ON e.course_id = c.course_id
# MAGIC     INNER JOIN edu_dev.silver.students s
# MAGIC         ON s.student_id = e.student_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 3.2 — Create a materialized view for department statistics
# MAGIC
# MAGIC Create a materialized view `edu_dev.gold.vw_department_enrollment_stats` that pre-computes the following per academic department:
# MAGIC
# MAGIC | Output column | Description |
# MAGIC |--------------|-------------|
# MAGIC | `department` | Academic department name |
# MAGIC | `total_enrollments` | Total number of enrollment records |
# MAGIC | `avg_grade` | Average grade, rounded to 2 decimal places |
# MAGIC | `distinct_students` | Number of unique students enrolled |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"What is the syntax for creating a materialized view in Azure Databricks that aggregates data from two joined tables?"*
# MAGIC
# MAGIC **Hint:** Use `CREATE MATERIALIZED VIEW`, join `enrollments` with `courses`, and use `COUNT()`, `ROUND(AVG(...), 2)`, and `COUNT(DISTINCT ...)`.
# MAGIC
# MAGIC > [!NOTE]
# MAGIC > Materialized views require a SQL warehouse to run. If this cell fails, check the compute selector at the top of the notebook and switch from **Serverless** compute to a **Serverless SQL warehouse**.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Create the edu_dev.gold.vw_department_enrollment_stats materialized view
# MAGIC CREATE OR REFRESH MATERIALIZED VIEW edu_dev.gold.vw_department_enrollment_stats AS
# MAGIC SELECT
# MAGIC     department,
# MAGIC     COUNT(DISTINCT email) AS num_students,
# MAGIC     COUNT(DISTINCT course_name) AS num_courses,
# MAGIC     COUNT(DISTINCT semester) AS num_semesters
# MAGIC FROM
# MAGIC     edu_dev.silver.vw_student_enrollments
# MAGIC GROUP BY
# MAGIC     department

# COMMAND ----------

# MAGIC %md
# MAGIC **✅ Test your materialized view** — Run the following query to verify it returns per-department aggregates:
# MAGIC
# MAGIC You should see one row per academic department with columns for `total_enrollments`, `avg_grade`, and `distinct_students`.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM edu_dev.gold.vw_department_enrollment_stats;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 4: Create a Volume and Read Files
# MAGIC
# MAGIC Volumes extend Unity Catalog governance to files, not just structured tables. In this exercise, you create a **managed volume** in the `bronze` schema to serve as a landing zone for raw CSV files — simulating files arriving from Lakeside University's external student information system.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 4.1 — Export View Results to CSV
# MAGIC
# MAGIC Export the query results from edu_dev.silver.vw_student_enrollments to CSV files stored in the Unity Catalog Managed Volume edu_dev.bronze.lab_files.
# MAGIC
# MAGIC The exported CSV files should include the transformed student enrollment data from the view.
# MAGIC
# MAGIC 🤖 Genie Code tip: Ask: "How can I export the results of a SQL query or view to CSV files in a Unity Catalog Volume using Databricks SQL?"
# MAGIC
# MAGIC Expected Result: CSV files containing the student enrollment records are written to the specified Volume location.
# MAGIC After completed, verify if your new Volume has following folder /Volumes/edu_dev/bronze/lab_files/student_enrollments_export/

# COMMAND ----------

# MAGIC %sql
# MAGIC INSERT OVERWRITE DIRECTORY
# MAGIC '/Volumes/edu_dev/bronze/lab_files/student_enrollments_export'
# MAGIC USING CSV
# MAGIC OPTIONS (
# MAGIC     'header' = 'true'
# MAGIC )
# MAGIC SELECT *
# MAGIC FROM edu_dev.silver.vw_student_enrollments;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 4.2 — Read the exported CSV data from the volume into a DataFrame
# MAGIC
# MAGIC Read the CSV data exported in the previous task from the Unity Catalog volume into a Spark DataFrame, and display its contents.
# MAGIC
# MAGIC The exported data is stored in the following directory:
# MAGIC
# MAGIC `/Volumes/edu_dev/bronze/lab_files/student_enrollments_export/`
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > "How do I read CSV data from a directory in a Unity Catalog volume into a PySpark DataFrame?"
# MAGIC
# MAGIC **Hint:** Use `spark.read.csv()` with `header=True` and `inferSchema=True` to read the CSV data from the directory. Then call `.display()` or `.show()` on the DataFrame.
# MAGIC
# MAGIC **Expected Result:** The DataFrame should contain the exported student enrollment records with column names from the CSV header.

# COMMAND ----------

student_wnrollments_df=spark.read.csv(
    "/Volumes/edu_dev/bronze/lab_files/student_enrollments_export",
    header=True,
    inferSchema=True,
)

display(student_wnrollments_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 5: Create a Reusable SQL Function
# MAGIC
# MAGIC Unity Catalog allows you to create **governed, reusable functions** that encapsulate business logic. Instead of repeating grade conversion logic in every query, you'll write it once as a SQL function and call it from any notebook or query in the workspace.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 5.1 — Create a grade classification function
# MAGIC
# MAGIC Create a SQL scalar function `edu_dev.silver.get_grade_classification` that accepts a `grade DECIMAL(4,2)` and returns a `STRING` letter classification based on the scale used at Lakeside University:
# MAGIC
# MAGIC | Grade range | Classification |
# MAGIC |-------------|----------------|
# MAGIC | ≥ 8.5 | `'A'` |
# MAGIC | ≥ 7.0 | `'B'` |
# MAGIC | ≥ 5.5 | `'C'` |
# MAGIC | ≥ 4.0 | `'D'` |
# MAGIC | < 4.0 | `'F'` |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I create a SQL scalar function in Unity Catalog that uses a CASE expression to return a letter grade based on a numeric score?"*
# MAGIC
# MAGIC **Hint:** Use `CREATE FUNCTION ... RETURNS STRING RETURN CASE WHEN ... END`.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Classify a numeric grade using Lakeside University's grading scale
# MAGIC CREATE OR REPLACE FUNCTION edu_dev.silver.get_grade_classification(grade DECIMAL(4, 2))
# MAGIC RETURNS STRING
# MAGIC RETURN CASE
# MAGIC     WHEN grade >= 8.5 THEN 'A'
# MAGIC     WHEN grade >= 7.0 THEN 'B'
# MAGIC     WHEN grade >= 5.5 THEN 'C'
# MAGIC     WHEN grade >= 4.0 THEN 'D'
# MAGIC     ELSE 'F'
# MAGIC END

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 5.2 — Test the function
# MAGIC
# MAGIC Query `edu_dev.silver.enrollments` and apply your new function to produce a `grade_classification` column for each row. Include: `enrollment_id`, `student_id`, `course_id`, `semester`, `grade`, and `grade_classification`.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I call a Unity Catalog user-defined function in a SELECT statement in Azure Databricks?"*

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Query edu_dev.silver.enrollments and call get_grade_classification on the grade column
# MAGIC SELECT * , edu_dev.silver.get_grade_classification(grade) as grade_classification
# MAGIC FROM edu_dev.silver.enrollments

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 6: DDL Operations
# MAGIC
# MAGIC Unity Catalog objects evolve over time as requirements change. In this exercise, you use `ALTER` statements to:
# MAGIC 1. Extend the `students` table with a new column.
# MAGIC 2. Apply governance **tags** to the `edu_dev` catalog.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 6.1 — Add a column to the students table
# MAGIC
# MAGIC The student registration system has been updated to capture phone numbers. Add a nullable `phone_number` column of type `STRING` to `edu_dev.silver.students`.
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I add a new nullable column to an existing Delta table in Azure Databricks using SQL?"*
# MAGIC
# MAGIC **Hint:** Use `ALTER TABLE`.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Add a phone_number (STRING) column to edu_dev.silver.students
# MAGIC ALTER TABLE edu_dev.silver.students
# MAGIC ADD COLUMN phone_number STRING

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 6.2 — Apply tags to the catalog
# MAGIC
# MAGIC Apply the following tags to the `edu_dev` catalog to support governance and discoverability:
# MAGIC
# MAGIC | Tag key | Tag value |
# MAGIC |---------|----------|
# MAGIC | `environment` | `'development'` |
# MAGIC | `university` | `'lakeside'` |
# MAGIC | `data_classification` | `'internal'` |
# MAGIC
# MAGIC > 🤖 **Genie Code tip:** Ask:
# MAGIC > *"How do I set metadata tags on a Unity Catalog catalog using the ALTER CATALOG statement in Databricks?"*

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: Apply the three tags to the edu_dev catalog using ALTER CATALOG ... SET TAGS
# MAGIC ALTER CATALOG edu_dev SET TAGS (
# MAGIC   'environment' = 'development',
# MAGIC   'university' = 'lakeside',
# MAGIC   'data_classification' = 'internal'
# MAGIC )
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### Task 6.3 — Verify your work
# MAGIC
# MAGIC Run the following cells to confirm your catalog structure, table schemas, and tags are all in place. Compare the output with what you created throughout this lab.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Show all tables and views in the silver schema
# MAGIC SHOW TABLES IN edu_dev.silver;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Describe the students table — verify the new phone_number column is present
# MAGIC DESCRIBE TABLE edu_dev.silver.students;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Show catalog details
# MAGIC DESCRIBE CATALOG EXTENDED edu_dev;

# COMMAND ----------

# MAGIC %sql 
# MAGIC -- Query tags via information schema (structured way)
# MAGIC SELECT *
# MAGIC FROM system.information_schema.catalog_tags
# MAGIC WHERE catalog_name = 'edu_dev';

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC
# MAGIC ## Next steps
# MAGIC
# MAGIC You have completed all notebook exercises. Return to the **lab instructions** and continue with:
# MAGIC
# MAGIC - **Exercise**: Configure an AI/BI Genie Space (optional)
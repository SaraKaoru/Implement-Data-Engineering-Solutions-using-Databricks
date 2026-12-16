# Databricks notebook source
# MAGIC %md
# MAGIC ## Exercise 1: Running Python Code
# MAGIC
# MAGIC In Azure Databricks, notebooks support multiple programming languages. Python is the most commonly used language for data engineering tasks.
# MAGIC
# MAGIC **Scenario:** You are a data engineer at *CityMoves Transit*. Your team wants a quick way to display summary information about a specific transit route in the console during development.
# MAGIC
# MAGIC **Your task:** In the cell below, write Python code that:
# MAGIC
# MAGIC 1. Defines three variables: `route_name`, `origin`, and `destination` with values of your choice (use the routes from the `routes.csv` file as inspiration).
# MAGIC 2. Prints a formatted message that summarises the route. For example:
# MAGIC    `Route: City Express | From: Central Station → To: Airport Terminal`
# MAGIC
# MAGIC > 💬 **Genie Code tip:** Open Genie Code panel and type:
# MAGIC > *"Write Python code to define three route variables and print a formatted summary message"*
# MAGIC > Use the suggestion as a starting point, then personalise the values.

# COMMAND ----------

route_name = "City Express"
origin = "Central Station"      
destination = "Airport Terminal"

print(f"Route: {route_name} | From: {origin} → To: {destination}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 2: Running SQL Commands
# MAGIC
# MAGIC Azure Databricks notebooks natively support SQL alongside Python. You can switch the language of any cell using **magic commands** — special directives that start with `%`. For example, `%sql` tells Databricks to interpret the cell as SQL.
# MAGIC
# MAGIC **Scenario:** The CityMoves Transit operations team works primarily with SQL. You want to demonstrate that SQL works seamlessly in the same notebook where you write Python.
# MAGIC
# MAGIC **Your task:** In the cell below, use the `%sql` magic command to write a SQL statement that:
# MAGIC
# MAGIC 1. Returns the current date and time.
# MAGIC 2. Returns a label such as `'CityMoves Transit'` as a column called `system_name`.
# MAGIC
# MAGIC The result should be a single-row table with at least two columns.
# MAGIC
# MAGIC > 💬 **Genie Code tip:** Ask Genie Code:
# MAGIC > *"Write a SQL SELECT statement in a Databricks notebook that returns the current timestamp and a string literal as named columns"*
# MAGIC > Remember to start your cell with `%sql`.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT current_timestamp() , 'CityMoves Transit' AS system_name

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exercise 3: Documenting with Markdown
# MAGIC
# MAGIC Notebooks in Azure Databricks can contain **Markdown cells** — cells that render formatted text, headings, bullet points, links, and even images. Markdown documentation makes notebooks easier to read and share with colleagues.
# MAGIC
# MAGIC **Scenario:** You are preparing this notebook to share with the rest of the CityMoves Transit data team. You want to add a proper introduction cell that explains the purpose of the notebook.
# MAGIC
# MAGIC **Your task:** Edit the cell below (which is currently a Markdown cell with placeholder content) to include:
# MAGIC
# MAGIC 1. A top-level heading (`#`) that names this notebook.
# MAGIC 2. A short paragraph (2–3 sentences) describing the purpose of the notebook in the context of CityMoves Transit.
# MAGIC 3. A bulleted list (`-`) of at least three things a reader will find in this notebook.
# MAGIC
# MAGIC > 💬 **Genie Code tip:** Select this markdown cell and ask Genie Code:
# MAGIC > *"Write a Markdown introduction cell for a data engineering notebook about a public transit system called CityMoves Transit"*
# MAGIC > Refine the generated text as you see fit.

# COMMAND ----------

# MAGIC %md
# MAGIC
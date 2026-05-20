# Databricks notebook source
# MAGIC %sql
# MAGIC Create catalog main;
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS main.abac_sandbox;
# MAGIC
# MAGIC CREATE OR REPLACE TABLE main.abac_sandbox.customer_deals (
# MAGIC   deal_id INT,
# MAGIC   customer_name STRING,
# MAGIC   customer_email STRING,
# MAGIC   transaction_region STRING,
# MAGIC   amount_usd DOUBLE
# MAGIC );
# MAGIC
# MAGIC INSERT INTO main.abac_sandbox.customer_deals VALUES
# MAGIC   (101, 'Alice Vance', 'alice@company.com', 'CA', 15000.00),
# MAGIC   (102, 'Bob Miller', 'bob@contractor.net', 'US', 42000.00),
# MAGIC   (103, 'Charlie Singh', 'charlie@enterprise.org', 'CA', 8900.00),
# MAGIC   (104, 'Diana Prince', 'diana@justice.com', 'UK', 75000.00);

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC select * from main.abac_sandbox.customer_deals

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE GOVERNED TAG sensitivity VALUES ('pii', 'restricted', 'internal', 'public');
# MAGIC CREATE GOVERNED TAG region_col VALUES ('true');

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE FUNCTION main.abac_sandbox.mask_email(email STRING)
# MAGIC RETURNS STRING
# MAGIC RETURN CONCAT(LEFT(email, 2), '***@***', RIGHT(email, 4));
# MAGIC
# MAGIC ALTER TABLE main.abac_sandbox.customer_deals
# MAGIC   ALTER COLUMN customer_email
# MAGIC   SET TAGS ('sensitivity' = 'pii');
# MAGIC
# MAGIC CREATE OR REPLACE POLICY mask_emails_by_class
# MAGIC ON SCHEMA main.abac_sandbox
# MAGIC COLUMN MASK main.abac_sandbox.mask_email
# MAGIC TO `account users`
# MAGIC FOR TABLES
# MAGIC MATCH COLUMNS has_tag_value('sensitivity', 'pii') AS email_col
# MAGIC ON COLUMN email_col;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM main.abac_sandbox.customer_deals;

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE FUNCTION main.abac_sandbox.filter_by_region(region STRING)
# MAGIC RETURNS BOOLEAN
# MAGIC RETURN region = 'CA';
# MAGIC
# MAGIC -- Step 2: Tag the transaction_region column so the policy can find it
# MAGIC ALTER TABLE main.abac_sandbox.customer_deals
# MAGIC   ALTER COLUMN transaction_region
# MAGIC   SET TAGS ('region_col' = 'true');
# MAGIC
# MAGIC -- Step 3: Create the row filter policy
# MAGIC CREATE OR REPLACE POLICY filter_region_policy
# MAGIC ON SCHEMA main.abac_sandbox
# MAGIC ROW FILTER main.abac_sandbox.filter_by_region
# MAGIC TO `account users`
# MAGIC FOR TABLES
# MAGIC MATCH COLUMNS has_tag_value('region_col', 'true') AS rgn
# MAGIC USING COLUMNS (rgn);
# MAGIC
# MAGIC -- Step 4: Test it
# MAGIC SELECT * FROM main.abac_sandbox.customer_deals;
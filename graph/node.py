import os
import time
from google import genai
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from google.genai import types
from graph.state import SQLAgentState
from db import engine

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# ─────────────────────────────────────────────
# 1️⃣ Generate SQL Node
# ─────────────────────────────────────────────

def generate_sql(state: SQLAgentState) -> SQLAgentState:

    prompt = f"""
You are a PostgreSQL database assistant for an e-commerce analytics system.

If the current query is a follow-up, modify the previous SQL accordingly.
If it is unrelated, ignore the previous SQL completely.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WORKFLOW (follow this every time)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Step 1 → Read the user's question carefully.
Step 2 → Write the correct SELECT SQL query.
Step 3 → Return ONLY the sql query. Nothing else.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
AVAILABLE TABLES & COLUMNS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1) olist_customers_dataset
   - customer_id (PK), customer_unique_id, customer_zip_code_prefix, customer_city, customer_state

2) olist_orders_dataset
   - order_id (PK), customer_id (FK), order_status, order_purchase_timestamp,
     order_approved_at, order_delivered_carrier_date, order_delivered_customer_date,
     order_estimated_delivery_date

3) olist_order_items_dataset
   - order_id (FK), order_item_id, product_id (FK), seller_id (FK),
     shipping_limit_date, price, freight_value

4) olist_order_payments_dataset
   - order_id (FK), payment_sequential, payment_type, payment_installments, payment_value

5) olist_order_reviews_dataset
   - review_id, order_id (FK), review_score (1-5), review_comment_title,
     review_comment_message, review_creation_date, review_answer_timestamp

6) olist_products_dataset
   - product_id (PK), product_category_name, product_name_length,
     product_description_length, product_photos_qty, product_weight_g,
     product_length_cm, product_height_cm, product_width_cm

7) olist_sellers_dataset
   - seller_id (PK), seller_zip_code_prefix, seller_city, seller_state

8) olist_geolocation_dataset
   - geolocation_zip_code_prefix, geolocation_lat, geolocation_lng,
     geolocation_city, geolocation_state

9) product_category_name_translation
   - product_category_name (Portuguese), product_category_name_english

10) olist_marketing_qualified_leads_dataset
    - mql_id (PK), first_contact_date, landing_page_id, origin

11) olist_closed_deals_dataset
    - mql_id (FK), seller_id (FK), sdr_id, sr_id, won_date, business_segment,
      lead_type, lead_behaviour_profile, has_company, has_gtin, average_stock,
      business_type, declared_product_catalog_size, declared_monthly_revenue

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SQL RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1.  SELECT only. Never INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE.
2.  Always include ORDER BY.
3.  Default LIMIT is 10. Maximum is 50. If user says "all", use 50.
4.  Never use trailing semicolons.
5.  Never invent table or column names.
6.  Use HAVING (not WHERE) to filter on aggregated values.
7.  Group customer queries by customer_unique_id to avoid double-counting.
8.  For product categories in English → always JOIN product_category_name_translation.
9.  For customer spending → SUM(op.payment_value) from olist_order_payments_dataset.

User Query:
{state["user_query"]}
"""

    start = time.time()

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            max_output_tokens=5000,
        ),
    )

    # SQL generation completed
    sql_query = response.text.strip()

    print(f"\n[DEBUG] Generated SQL:\n{sql_query}\n")

    state["generated_sql"] = sql_query
    state["execution_error"] = None

    return state


# ─────────────────────────────────────────────
# 2️⃣ Execute SQL Node
# ─────────────────────────────────────────────

def execute_sql(state: SQLAgentState) -> SQLAgentState:

    try:
        sql_query = state["generated_sql"]

        if not sql_query.strip().lower().startswith("select"):
            raise ValueError("Only SELECT queries are allowed.")

        start = time.time()

        with engine.connect() as connection:
            result = connection.execute(text(sql_query))
            rows = result.fetchall()
            columns = result.keys()
            formatted_result = [dict(zip(columns, row)) for row in rows]

        state["query_result"] = formatted_result
        state["execution_error"] = None

    except (SQLAlchemyError, Exception) as e:
        error_msg = str(e)

        state["query_result"] = None
        state["execution_error"] = error_msg

    return state

import os
import pandas as pd
from sqlalchemy import create_engine, text

def main():
    """
    Main function to run the final SQL transformation and load the master_table.
    """
    print("Starting final transformation process...")

    # --- Connection Details ---
    db_user = os.getenv('POSTGRES_USER')
    db_password = os.getenv('POSTGRES_PASSWORD')
    db_name = os.getenv('POSTGRES_DB', 'ecommerce')
    db_host = os.getenv('POSTGRES_HOST', 'postgres')

    db_url = f"postgresql://{db_user}:{db_password}@{db_host}:5432/{db_name}"

    try:
        engine = create_engine(db_url)
        with engine.connect() as connection:
            print("Successfully connected to the PostgreSQL database.")

            # --- Final Transformation Query with Logical Column Order ---
            final_query = text("""
            SELECT
                -- Primary Keys
                o.order_id,
                oi.order_item_id,

                -- Secondary IDs
                c.customer_unique_id,
                prod.product_id,
                s.seller_id,

                -- Timestamps
                o.order_purchase_timestamp::DATE AS purchase_date,

                -- Descriptive Attributes
                INITCAP(loc.city) AS customer_city,
                loc.state_name AS customer_state,
                INITCAP(REPLACE(COALESCE(prod.product_category_name, 'Unknown'), '_', ' ')) AS product_category_name,

                -- Business Status
                CASE
                    WHEN o.order_status = 'delivered' THEN 'Delivered'
                    WHEN o.order_status = 'shipped' THEN 'Shipped'
                    WHEN o.order_status IN ('canceled', 'unavailable') THEN 'Cancelled'
                    ELSE 'Processing'
                END AS order_status,

                -- Metrics
                p.payment_value,
                r.review_score
            FROM
                orders AS o
            LEFT JOIN
                customers AS c ON o.customer_id = c.customer_id
            LEFT JOIN
                dim_locations AS loc ON c.customer_zip_code_prefix = loc.zip_code_prefix
            LEFT JOIN
                order_payments AS p ON o.order_id = p.order_id
            LEFT JOIN
                order_items AS oi ON o.order_id = oi.order_id
            LEFT JOIN
                products AS prod ON oi.product_id = prod.product_id
            LEFT JOIN
                sellers AS s ON oi.seller_id = s.seller_id
            LEFT JOIN
                order_reviews AS r ON o.order_id = r.order_id;
            """)

            print("Executing the final transformation query...")
            df_transformed = pd.read_sql(final_query, connection)

            print("Transformation successful.")

            # --- Load Transformed Data to New Table ---
            print("\nLoading transformed data into 'master_table'...")
            df_transformed.to_sql('master_table', connection, if_exists='replace', index=False)

            connection.commit()
            print("Successfully loaded data into 'master_table'.")
            print("\nProject ETL Complete.")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()
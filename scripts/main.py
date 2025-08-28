import os
import pandas as pd
from sqlalchemy import create_engine

def load_csv_to_postgres(file_path, table_name, engine):
    """
    Reads a CSV file and loads its data into a PostgreSQL table.

    Args:
        file_path (str): The full path to the CSV file inside the container.
        table_name (str): The name of the target table in the database.
        engine: The SQLAlchemy engine for the database connection.
    """
    print(f"Loading data from {os.path.basename(file_path)} into '{table_name}' table...")
    df = pd.read_csv(file_path)
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    print(f"Successfully loaded {len(df)} rows.")

#main(): This function now orchestrates the process.
#It sets up the connection and then calls our loading function.
def main():
    """
    Main function to run the ETL process.
    """
    # --- Connection Details ---
    db_user = os.getenv('POSTGRES_USER')
    db_password = os.getenv('POSTGRES_PASSWORD')
    db_name = 'ecommerce'
    db_host = 'postgres'
    db_port = '5432'

    db_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    try:
        engine = create_engine(db_url)
        print("Successfully connected to the PostgreSQL database.\n")

        # Define the files and their corresponding table names
        files_to_load = {
            'olist_customers_dataset.csv': 'customers',
            'olist_geolocation_dataset.csv': 'geolocation',
            'olist_order_items_dataset.csv': 'order_items',
            'olist_order_payments_dataset.csv': 'order_payments',
            'olist_order_reviews_dataset.csv': 'order_reviews',
            'olist_orders_dataset.csv': 'orders',
            'olist_products_dataset.csv': 'products',
            'olist_sellers_dataset.csv': 'sellers',
            'product_category_name_translation.csv': 'product_category_name_translation'
        }

        # Loop through the dictionary and load each file
        for csv_file, table_name in files_to_load.items():
            file_path = f'/app/data/{csv_file}'
            load_csv_to_postgres(file_path, table_name, engine)

        print("\nETL process for loading all raw data completed successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")

# This is a standard Python convention that
# ensures the main() function is called when the script is executed.
if __name__ == "__main__":
    main()
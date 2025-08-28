import os
import pandas as pd
from sqlalchemy import create_engine, text

def main():
    """
    Consolidates location data and translates state codes into a single dimension table.
    """
    print("Starting dimension creation process...")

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

            # --- 1. Extract Location Data ---
            print("Extracting location data...")
            customers_sql = text("SELECT customer_zip_code_prefix, customer_city, customer_state FROM customers;")
            df_customers = pd.read_sql(customers_sql, connection)

            sellers_sql = text("SELECT seller_zip_code_prefix, seller_city, seller_state FROM sellers;")
            df_sellers = pd.read_sql(sellers_sql, connection)

            geo_sql = text("SELECT geolocation_zip_code_prefix, geolocation_city, geolocation_state FROM geolocation;")
            df_geo = pd.read_sql(geo_sql, connection)

            # --- 2. Standardize Column Names ---
            print("Standardizing column names...")
            df_customers.rename(columns={'customer_zip_code_prefix': 'zip_code_prefix', 'customer_city': 'city', 'customer_state': 'state_code'}, inplace=True)
            df_sellers.rename(columns={'seller_zip_code_prefix': 'zip_code_prefix', 'seller_city': 'city', 'seller_state': 'state_code'}, inplace=True)
            df_geo.rename(columns={'geolocation_zip_code_prefix': 'zip_code_prefix', 'geolocation_city': 'city', 'geolocation_state': 'state_code'}, inplace=True)

            # --- 3. Combine and Deduplicate ---
            print("Combining and deduplicating location data...")
            df_locations = pd.concat([df_customers, df_sellers, df_geo], ignore_index=True)
            df_locations.drop_duplicates(inplace=True)
            df_locations.dropna(inplace=True)

            # --- 4. Translate State Codes ---
            print("Translating state codes to full names...")
            state_mapping = {
                'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas', 'BA': 'Bahia',
                'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo', 'GO': 'Goiás',
                'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul', 'MG': 'Minas Gerais',
                'PA': 'Pará', 'PB': 'Paraíba', 'PR': 'Paraná', 'PE': 'Pernambuco', 'PI': 'Piauí',
                'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte', 'RS': 'Rio Grande do Sul',
                'RO': 'Rondônia', 'RR': 'Roraima', 'SC': 'Santa Catarina', 'SP': 'São Paulo',
                'SE': 'Sergipe', 'TO': 'Tocantins'
            }
            df_locations['state_name'] = df_locations['state_code'].map(state_mapping)

            # --- 5. Load to Database ---
            print(f"Loading {len(df_locations)} unique locations into 'dim_locations' table...")
            df_locations.to_sql('dim_locations', connection, if_exists='replace', index=True, index_label='location_id')

            connection.execute(text('ALTER TABLE dim_locations ADD PRIMARY KEY (location_id);'))
            connection.commit()

            print("Successfully created and populated 'dim_locations' table.")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()
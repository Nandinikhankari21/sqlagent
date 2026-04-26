import os
import sys
import pandas as pd
from sqlalchemy.exc import OperationalError

from db import engine, DATABASE_URL


def mask_database_url(url: str) -> str:
    if '://' not in url or '@' not in url:
        return url

    scheme, rest = url.split('://', 1)
    creds, host = rest.split('@', 1)
    if ':' not in creds:
        return url

    user, _ = creds.split(':', 1)
    return f"{scheme}://{user}:*****@{host}"

data_path = os.path.join(os.path.dirname(__file__), 'data')

if not os.path.exists(data_path):
    print(f"Error: Folder {data_path} not found!")
    sys.exit(1)

print(f"Using DATABASE_URL: {mask_database_url(DATABASE_URL)}")

try:
    with engine.connect():
        pass
except OperationalError as exc:
    print("PostgreSQL connection failed.")
    print("Please verify DATABASE_URL in .env and ensure your database credentials are correct.")
    print(f"Configured URL: {mask_database_url(DATABASE_URL)}")
    print("Error:", exc)
    sys.exit(1)

for file in os.listdir(data_path):
    if file.endswith('.csv'):
        table_name = file.replace('.csv', '').replace('-', '_')
        print(f"Loading {file} into table {table_name}...")

        df = pd.read_csv(os.path.join(data_path, file))
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Successfully loaded {len(df)} rows.")

print("All done!")
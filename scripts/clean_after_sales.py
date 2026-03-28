import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.dialects.mysql import insert
from datetime import datetime

# -----------------------------
# 0. LOGIKA RELATIVE PATH (PENTING)
# -----------------------------
# __file__ adalah lokasi file scripts/clean_after_sales.py
# dirname 1x = folder 'scripts'
# dirname 2x = folder utama 'majujaya-etl'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Definisi folder secara dinamis
LOG_FOLDER = os.path.join(BASE_DIR, "log")

# -----------------------------
# 1. DATABASE CONNECTION
# -----------------------------
USER = "root"
PASSWORD = "root123"
HOST = "localhost"
DATABASE = "db_majujaya"

DB_URL = f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}/{DATABASE}"
engine = create_engine(DB_URL)

# -----------------------------
# 2. LOAD RAW DATA
# -----------------------------
try:
    df = pd.read_sql("SELECT * FROM after_sales_raw", con=engine)
    original_df = df.copy()
    print(f"📥 Loaded {len(df)} rows from after_sales_raw")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit()

# -----------------------------
# 3. CLEANING STEPS
# -----------------------------
df = df.dropna(subset=['service_ticket', 'vin'])
df['model'] = df['model'].astype(str).str.strip().str.upper()
df['service_type'] = df['service_type'].astype(str).str.strip().str.upper()

def clean_date_pro(series):
    parsed = pd.to_datetime(series, errors='coerce')
    mask_fail = parsed.isna() & series.notna() & (series != 'NULL')
    if mask_fail.any():
        parsed[mask_fail] = pd.to_datetime(series[mask_fail], dayfirst=True, errors='coerce')
    return parsed

df['service_date'] = clean_date_pro(df['service_date'])
df['created_at'] = clean_date_pro(df['created_at'])
df = df.replace({np.nan: None})
df = df.drop_duplicates(subset=['service_ticket'], keep='last')

# -----------------------------
# 4. LOGGING (MENGGUNAKAN RELATIVE PATH)
# -----------------------------
df_missing = original_df[~original_df.index.isin(df.index)]
if not df_missing.empty:
    # Memastikan folder log ada
    if not os.path.exists(LOG_FOLDER): 
        os.makedirs(LOG_FOLDER)
    
    file_name = f"log_missing_aftersales_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    file_path = os.path.join(LOG_FOLDER, file_name)
    
    df_missing.to_csv(file_path, index=False)
    print(f"⚠ {len(df_missing)} rows filtered. Log: {file_path}")

# -----------------------------
# 5. UPSERT LOGIC
# -----------------------------
def upsert_to_mysql(engine, df, table_name):
    if df.empty: return
    metadata = MetaData()
    table = Table(table_name, metadata, autoload_with=engine)
    data_list = df.to_dict(orient='records')
    
    stmt = insert(table).values(data_list)
    update_dict = {
        'vin': stmt.inserted.vin,
        'customer_id': stmt.inserted.customer_id,
        'model': stmt.inserted.model,
        'service_date': stmt.inserted.service_date,
        'service_type': stmt.inserted.service_type,
        'created_at': stmt.inserted.created_at
    }
    
    upsert_stmt = stmt.on_duplicate_key_update(**update_dict)
    with engine.begin() as conn:
        conn.execute(upsert_stmt)
    print(f"✅ Cleaned data synced. {len(df)} records processed.")

upsert_to_mysql(engine, df, 'after_sales_clean')
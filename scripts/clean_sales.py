import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.dialects.mysql import insert
from datetime import datetime

# -----------------------------
# 0. LOGIKA RELATIVE PATH (PENTING)
# -----------------------------
# __file__ adalah lokasi file scripts/clean_sales.py
# dirname 1x = folder 'scripts'
# dirname 2x = folder utama 'majujaya-etl'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Definisi folder secara dinamis berdasarkan lokasi proyek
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
    df = pd.read_sql("SELECT * FROM sales_raw", con=engine)
    original_df = df.copy()
    print(f"📥 Loaded {len(df)} rows from sales_raw")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit()

# -----------------------------
# 3. CLEANING STEPS
# -----------------------------
# A. Handle Null: VIN adalah identitas unik kendaraan, tidak boleh kosong
df = df.dropna(subset=['vin', 'customer_id'])

# B. Price Normalization: 350.000.000 -> 350000000.0
if df['price'].dtype == 'object':
    df['price'] = df['price'].astype(str).str.replace('.', '', regex=False).astype(float)

# C. Text Normalization: Brand/Model biasanya standar Uppercase
df['model'] = df['model'].astype(str).str.strip().str.upper()

# D. Professional Date Cleaning
def clean_date_pro(series):
    parsed = pd.to_datetime(series, errors='coerce')
    mask_fail = parsed.isna() & series.notna() & (series != 'NULL')
    if mask_fail.any():
        parsed[mask_fail] = pd.to_datetime(series[mask_fail], dayfirst=True, errors='coerce')
    return parsed

df['invoice_date'] = clean_date_pro(df['invoice_date'])
df['created_at'] = clean_date_pro(df['created_at'])

# E. Fix NaT for MySQL
df = df.replace({np.nan: None})

# F. Deduplicate: Satu VIN hanya boleh ada satu record penjualan
df = df.drop_duplicates(subset=['vin'], keep='last')

# -----------------------------
# 4. LOGGING (MENGGUNAKAN RELATIVE PATH)
# -----------------------------
df_missing = original_df[~original_df.index.isin(df.index)]
if not df_missing.empty:
    # Memastikan folder log ada di dalam BASE_DIR
    if not os.path.exists(LOG_FOLDER): 
        os.makedirs(LOG_FOLDER)
    
    file_name = f"log_missing_sales_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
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
    
    # Update matching columns if VIN already exists
    update_dict = {
        'customer_id': stmt.inserted.customer_id,
        'model': stmt.inserted.model,
        'invoice_date': stmt.inserted.invoice_date,
        'price': stmt.inserted.price,
        'created_at': stmt.inserted.created_at
    }
    
    upsert_stmt = stmt.on_duplicate_key_update(**update_dict)
    with engine.begin() as conn:
        conn.execute(upsert_stmt)
    print(f"✅ Cleaned data synced. {len(df)} records processed (Inserted/Updated).")

upsert_to_mysql(engine, df, 'sales_clean')
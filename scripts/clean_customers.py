import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.dialects.mysql import insert
from datetime import datetime

# -----------------------------
# 0. LOGIKA RELATIVE PATH (PENTING)
# -----------------------------
# __file__ adalah lokasi file scripts/clean_customers.py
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
    df = pd.read_sql("SELECT * FROM customers_raw", con=engine)
    original_df = df.copy()
    print(f"📥 Loaded {len(df)} rows from customers_raw")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit()

# -----------------------------
# 3. CLEANING STEPS
# -----------------------------
# A. Handle Null: Buang jika ID atau Nama kosong (Identitas utama)
df = df.dropna(subset=['id', 'name'])

# B. Text Normalization
df['name'] = df['name'].astype(str).str.strip().str.title()

# C. Professional Date Cleaning (DOB & Created_at)
def clean_date_pro(series):
    # Langkah 1: Coba parsing standar (ISO: YYYY-MM-DD)
    parsed = pd.to_datetime(series, errors='coerce')
    
    # Langkah 2: Cari data yang gagal di langkah 1 tapi aslinya tidak kosong
    mask_fail = parsed.isna() & series.notna() & (series != 'NULL')
    
    if mask_fail.any():
        # Coba parsing ulang khusus yang gagal dengan format Indonesia/Eropa (DD/MM/YYYY)
        parsed[mask_fail] = pd.to_datetime(series[mask_fail], dayfirst=True, errors='coerce')
    
    return parsed

df['dob'] = clean_date_pro(df['dob'])
df['created_at'] = clean_date_pro(df['created_at'])

# Logika Bisnis: Data tahun 1900 sering dianggap dummy, kita set NULL agar report akurat
df.loc[df['dob'].dt.year <= 1900, 'dob'] = np.nan

# PENTING: Fix NaT/NaN menjadi None agar MySQL menerima NULL (Bukan error string 'NaT')
df = df.replace({np.nan: None})

# D. Deduplicate
df = df.drop_duplicates(subset=['id'], keep='last')

# -----------------------------
# 4. LOGGING (MENGGUNAKAN RELATIVE PATH)
# -----------------------------
df_missing = original_df[~original_df.index.isin(df.index)]

if not df_missing.empty:
    # Memastikan folder log ada di dalam BASE_DIR
    if not os.path.exists(LOG_FOLDER):
        os.makedirs(LOG_FOLDER)
    
    file_name = f"log_missing_customers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    log_path = os.path.join(LOG_FOLDER, file_name)
    
    df_missing.to_csv(log_path, index=False)
    print(f"⚠ {len(df_missing)} rows filtered. Log saved to: {log_path}")

# -----------------------------
# 5. UPSERT LOGIC
# -----------------------------
def upsert_to_mysql(engine, df, table_name):
    if df.empty:
        print("ℹ No data to upload.")
        return

    metadata = MetaData()
    table = Table(table_name, metadata, autoload_with=engine)
    data_list = df.to_dict(orient='records')
    
    stmt = insert(table).values(data_list)
    
    # Update columns
    update_dict = {
        'name': stmt.inserted.name,
        'dob': stmt.inserted.dob,
        'created_at': stmt.inserted.created_at
    }
    
    upsert_stmt = stmt.on_duplicate_key_update(**update_dict)
    
    with engine.begin() as conn:
        conn.execute(upsert_stmt)
    print(f"✅ Cleaned data synced. {len(df)} records processed (Inserted/Updated).")

upsert_to_mysql(engine, df, 'customers_clean')
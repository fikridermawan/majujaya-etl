import os
import pandas as pd
from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.dialects.mysql import insert
from datetime import datetime

# -----------------------------
# 0. LOGIKA RELATIVE PATH (PENTING)
# -----------------------------
# __file__ adalah lokasi file scripts/clean_customer_addresses.py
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
    df = pd.read_sql("SELECT * FROM customer_addresses_raw", con=engine)
    original_df = df.copy()
    print(f"📥 Loaded {len(df)} rows from customer_addresses_raw")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit()

# -----------------------------
# 3. CLEANING STEPS
# -----------------------------
# A. Handle Null: Hapus row jika customer_id atau address kosong
df = df.dropna(subset=['customer_id', 'address'])

# B. Text Normalization: Strip spasi & Title Case (Penting agar 'Jakarta' == 'jakarta ')
for col in ['city', 'province', 'address']:
    df[col] = df[col].fillna('Unknown').astype(str).str.strip().str.title()

# C. Validate Date: Pastikan format tanggal valid
df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
df = df[df['created_at'].notna()]

# D. Deduplicate: Buang duplikat di level Pandas sebelum masuk ke DB
df = df.drop_duplicates(subset=['customer_id', 'address'], keep='last')

# -----------------------------
# 4. LOGGING (MENGGUNAKAN RELATIVE PATH)
# -----------------------------
df_missing = original_df[~original_df.index.isin(df.index)]

if not df_missing.empty:
    # Buat folder jika belum ada di BASE_DIR/log
    if not os.path.exists(LOG_FOLDER):
        os.makedirs(LOG_FOLDER)
    
    file_name = f"log_cleaning_addresses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    log_path = os.path.join(LOG_FOLDER, file_name)
    
    df_missing.to_csv(log_path, index=False)
    print(f"⚠ {len(df_missing)} rows filtered. Log saved to: {log_path}")

# -----------------------------
# 5. UPSERT LOGIC (Sycronize to DB)
# -----------------------------
def upsert_to_mysql(engine, df, table_name):
    if df.empty:
        print("ℹ No data to upload.")
        return

    metadata = MetaData()
    table = Table(table_name, metadata, autoload_with=engine)
    
    # Convert dataframe ke list of dictionaries
    data_list = df.to_dict(orient='records')
    
    # Prepare Insert Statement
    stmt = insert(table).values(data_list)
    
    # Define columns to update if duplicate key (Unique Index) is found
    update_dict = {
        'city': stmt.inserted.city,
        'province': stmt.inserted.province,
        'address': stmt.inserted.address,
        'created_at': stmt.inserted.created_at
    }
    
    upsert_stmt = stmt.on_duplicate_key_update(**update_dict)
    
    with engine.begin() as conn:
        conn.execute(upsert_stmt)
    print(f"✅ Cleaned data synced. {len(df)} records processed (Inserted/Updated).")

# Eksekusi sinkronisasi
upsert_to_mysql(engine, df, 'customer_addresses_clean')
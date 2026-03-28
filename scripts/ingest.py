import pandas as pd
import glob
import os
from sqlalchemy import create_engine
from datetime import datetime

# 1. Konfigurasi Database
USER = "root"
PASSWORD = "root123"
HOST = "localhost"
DATABASE = "db_majujaya"

DB_URL = f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}/{DATABASE}"
engine = create_engine(DB_URL)

# 2. Konfigurasi Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

def ingest_daily_addresses():
    today_str = datetime.now().strftime('%Y%m%d')
    file_pattern = os.path.join(DATA_DIR, f"customer_addresses_{today_str}.csv")
    
    files = glob.glob(file_pattern)
    
    if not files:
        print(f"❌ File tidak ditemukan: {file_pattern}")
        return

    for file_path in files:
        print(f"⏳ Memproses file: {os.path.basename(file_path)}...")
        
        try:
            # Membaca CSV dengan delimiter titik koma
            df = pd.read_csv(file_path, sep=';')
            df.columns = df.columns.str.strip()
            
            # --- PERBAIKAN FORMAT TANGGAL ---
            # Mengubah '01/03/2026 14:24' menjadi format standar ISO (YYYY-MM-DD)
            df['created_at'] = pd.to_datetime(df['created_at'], dayfirst=True)
            # --------------------------------
            
            # Ingestion ke Table MySQL
            df.to_sql('customer_addresses_raw', con=engine, if_exists='append', index=False)
            
            print(f"✅ Berhasil ingest {len(df)} baris ke table 'customer_addresses_raw'.")
            
        except Exception as e:
            print(f"⚠️ Terjadi kesalahan: {e}")

if __name__ == "__main__":
    ingest_daily_addresses()
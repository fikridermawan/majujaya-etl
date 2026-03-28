import os
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

# -----------------------------
# 0. LOGIKA RELATIVE PATH (PENTING)
# -----------------------------
# __file__ adalah lokasi file scripts/generate_service_report.py
# dirname 1x = folder 'scripts'
# dirname 2x = folder utama 'majujaya-etl'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Definisi path secara dinamis berdasarkan lokasi proyek
SQL_PATH = os.path.join(BASE_DIR, "sql", "report_customer_service.sql")
REPORT_DIR = os.path.join(BASE_DIR, "report")

# -----------------------------
# 1. KONFIGURASI DATABASE
# -----------------------------
DB_URL = "mysql+pymysql://root:root123@localhost/db_majujaya"
TABLE_NAME = "service_priority_datamart"

engine = create_engine(DB_URL)

def generate_service_report():
    print(f"🚀 Memproses Report: {TABLE_NAME}...")

    # Cek apakah file SQL ada di folder /sql
    if not os.path.exists(SQL_PATH):
        print(f"❌ Error: File SQL tidak ditemukan di {SQL_PATH}")
        return

    # Pastikan folder /report sudah ada, jika belum buat otomatis
    if not os.path.exists(REPORT_DIR):
        os.makedirs(REPORT_DIR)

    # 1. Buat Nama File Unik dengan Timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"customer_service_report_{timestamp}.csv"
    csv_output = os.path.join(REPORT_DIR, file_name)

    # 2. Baca Query SQL dari file fisik
    with open(SQL_PATH, 'r') as f:
        query_raw = f.read()

    try:
        # 3. Eksekusi Query ke Database
        with engine.connect() as conn:
            df = pd.read_sql(text(query_raw), conn)

        if df.empty:
            print("⚠ Data hasil query kosong. Tidak ada yang disimpan.")
            return

        # 4. Simpan ke Tabel Datamart (Truncate & Load)
        with engine.begin() as conn:
            # Kosongkan tabel lama agar data tidak double saat dijalankan ulang
            conn.execute(text(f"TRUNCATE TABLE {TABLE_NAME}"))
            # Masukkan data baru hasil perhitungan query
            df.to_sql(TABLE_NAME, con=conn, if_exists='append', index=False)
            print(f"✅ Tabel {TABLE_NAME} di database berhasil diperbarui.")

        # 5. Export ke File CSV
        df.to_csv(csv_output, index=False)
        print(f"✅ File CSV berhasil dibuat: {csv_output}")

    except Exception as e:
        print(f"❌ Terjadi kesalahan: {e}")

if __name__ == "__main__":
    generate_service_report()
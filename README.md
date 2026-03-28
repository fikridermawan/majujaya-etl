Maju Jaya ETL Pipeline Project

Proyek ini adalah sistem ETL (Extract, Transform, Load) sederhana untuk mengelola data penjualan dan layanan pelanggan di Maju Jaya.

Struktur Folder

    /data: File CSV sumber (Raw Data).

    /scripts: Skrip Python untuk Ingestion, Cleaning, dan Reporting.

    /sql: Logika bisnis dalam format SQL.

    /DB: Skema tabel database (DDL).

    /log: Catatan audit proses pembersihan data.

Cara Menjalankan Sistem

    Database: Jalankan perintah docker-compose up -d di terminal untuk menyalakan MySQL melalui Docker.

    Setup Library: Instal library yang dibutuhkan dengan perintah pip install -r requirements.txt.

    Ingestion: Jalankan skrip python scripts/ingest.py untuk menarik data masuk.

    Cleaning: Jalankan skrip di folder /scripts dengan awalan clean_ untuk membersihkan data mentah.

    Report: Jalankan skrip di folder /scripts dengan awalan report_ untuk menghasilkan laporan final.
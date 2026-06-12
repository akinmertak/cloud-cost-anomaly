import os
import pandas as pd
from google.cloud import bigquery
from google.auth.exceptions import DefaultCredentialsError

def fetch_gcp_borg_telemetry():
    print("\n--- 🔍 GCP Borg Cluster Gerçek Telemetri Verisi Çekiliyor ---")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    raw_dir = os.path.join(current_dir, "..", "data", "raw")
    os.makedirs(raw_dir, exist_ok=True)
    file_path = os.path.join(raw_dir, "gcp_real_cluster_usage.csv")

    # BigQuery istemcisini başlatıyoruz
    try:
        # Google'a doğrudan projemizin adını veriyoruz
        client = bigquery.Client(project="fit-land-472217-n2")
    except DefaultCredentialsError:
        print("[HATA] Google Cloud kimlik bilgileri bulunamadı!")
        print("Lütfen terminalde 'gcloud auth application-default login' komutunu çalıştırın.")
        return

    # Google'ın 2019 Borg kümesinden gerçek 2000 satırlık sistem izleme (monitoring) verisi
    query = """
        SELECT time, machine_id, collection_type, alloc_collection_id, cpu_usage, memory_usage
        FROM `bigquery-public-data.google_cloud_cluster_usage.machine_events`
        WHERE cpu_usage IS NOT NULL AND memory_usage IS NOT NULL
        LIMIT 2000
    """
    
    print("[INFO] BigQuery'ye sorgu atılıyor, lütfen bekleyin...")
    try:
        df = client.query(query).to_dataframe()
        df.to_csv(file_path, index=False)
        print(f"[BAŞARILI] {len(df)} satır gerçek GCP Borg verisi kaydedildi: {file_path}")
    except Exception as e:
        print(f"[HATA] Sorgu sırasında bir sorun oluştu: {e}")

if __name__ == "__main__":
    fetch_gcp_borg_telemetry()
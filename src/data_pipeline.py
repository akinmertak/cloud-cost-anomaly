import pandas as pd
import os
import requests

class CloudDataPipeline:
    def __init__(self, raw_dir="../data/raw", processed_dir="../data/processed"):
        self.raw_dir = raw_dir
        self.processed_dir = processed_dir
        os.makedirs(self.processed_dir, exist_ok=True)

    def normalize_kaggle_data(self):
        """Kaggle bütçe verisini (AWS ve Azure simülasyonu) FOCUS şemasına çevirir."""
        file_path = os.path.join(self.raw_dir, "cloud_budget_2023_dataset.csv")
        if not os.path.exists(file_path):
            return pd.DataFrame()
        
        df = pd.read_csv(file_path)
        df_unified = pd.DataFrame({
            'BilledDate': pd.to_datetime(df['date']),
            'ProviderName': df['cloud_provider'],
            'AccountId': df['account_id'],
            'ServiceName': df['service'],
            'RegionId': df['region'],
            'BilledCost': df['net_cost'],
            'Currency': df['currency'],
            'Tags': df['tags'],
            'IsAnomaly_GroundTruth': df['is_anomaly'] # Değerlendirme için saklıyoruz
        })
        return df_unified

    def normalize_gcp_data(self):
        """GCP gerçek kullanım faturasını FOCUS şemasına çevirir."""
        file_path = os.path.join(self.raw_dir, "gcp_final_approved_dataset.csv")
        if not os.path.exists(file_path):
            return pd.DataFrame()
            
        df = pd.read_csv(file_path)
        df['Usage Start Date'] = pd.to_datetime(df['Usage Start Date'], format='%d-%m-%Y %H:%M', errors='coerce')
        
        df_unified = pd.DataFrame({
            'BilledDate': df['Usage Start Date'].dt.normalize(),
            'ProviderName': 'GCP',
            'AccountId': 'gcp-acct-001',
            'ServiceName': df['Service Name'],
            'RegionId': df['Region/Zone'],
            'BilledCost': df['Unrounded Cost ($)'],
            'Currency': 'USD',
            'Tags': 'env=prod;provider=GCP;service=' + df['Service Name'].astype(str),
            'IsAnomaly_GroundTruth': 0 # Gerçek veride etiket yok
        })
        return df_unified

    def run_pipeline(self):
        """Tüm verileri birleştirip processed klasörüne kaydeder."""
        print("Normalizasyon pipeline'ı başlatılıyor...")
        df_kaggle = self.normalize_kaggle_data()
        df_gcp = self.normalize_gcp_data()
        
        df_final = pd.concat([df_kaggle, df_gcp], ignore_index=True)
        
        output_path = os.path.join(self.processed_dir, "universal_billing_data.csv")
        df_final.to_csv(output_path, index=False)
        print(f"Başarılı! Toplam {len(df_final)} satır evrensel şemaya (FOCUS) dönüştürüldü.")
        print(f"Dosya şuraya kaydedildi: {output_path}")
        return df_final

if __name__ == "__main__":
    pipeline = CloudDataPipeline()
    pipeline.run_pipeline()
import pandas as pd
import numpy as np
import os
from statsmodels.tsa.seasonal import STL
from sklearn.ensemble import IsolationForest
import warnings
warnings.filterwarnings('ignore') # Terminali temiz tutmak için

class CloudAnomalyDetector:
    def __init__(self):
        # Dosya yollarını dinamik ayarlıyoruzpython anomaly_model.py
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.processed_file = os.path.join(self.current_dir, "..", "data", "processed", "universal_billing_data.csv")
        self.results_file = os.path.join(self.current_dir, "..", "data", "processed", "anomalies_detected.csv")
        
    def load_data(self):
        df = pd.read_csv(self.processed_file)
        df['BilledDate'] = pd.to_datetime(df['BilledDate'])
        return df

    def detect_anomalies(self, df):
        # 1. Multi-granularity: Veriyi Sağlayıcı, Servis ve Bölge bazında günlük grupluyoruz
        grouped = df.groupby(['BilledDate', 'ProviderName', 'ServiceName', 'RegionId'])['BilledCost'].sum().reset_index()
        grouped = grouped.sort_values('BilledDate')
        
        results = []
        entities = grouped[['ProviderName', 'ServiceName', 'RegionId']].drop_duplicates()
        
        print(f"[*] Toplam {len(entities)} farklı alt kırılım (Servis/Bölge) analiz ediliyor...")
        
        for _, entity in entities.iterrows():
            # Sadece bu spesifik servisin/bölgenin verisini filtrele
            mask = (grouped['ProviderName'] == entity['ProviderName']) & \
                   (grouped['ServiceName'] == entity['ServiceName']) & \
                   (grouped['RegionId'] == entity['RegionId'])
            ts_data = grouped[mask].copy()
            
            # 2. STL Decomposition (En az 14 günlük veri varsa haftalık döngüyü temizle)
            if len(ts_data) >= 14:
                try:
                    stl = STL(ts_data['BilledCost'].values, period=7, robust=True)
                    res = stl.fit()
                    # Anomali modeline faturanın kendisini değil, trendden arındırılmış "kalıntıyı" (residual) veriyoruz
                    score_feature = res.resid.reshape(-1, 1)
                except:
                    score_feature = ts_data['BilledCost'].values.reshape(-1, 1)
            else:
                score_feature = ts_data['BilledCost'].values.reshape(-1, 1)
            
            # 3. Isolation Forest (Verideki %5'lik aykırı durumları anomali olarak etiketle)
            if len(score_feature) > 5: 
                model = IsolationForest(contamination=0.05, random_state=42)
                ts_data['IsAnomaly'] = model.fit_predict(score_feature)
                # Isolation Forest anomalileri -1, normalleri 1 yapar. Biz bunu 1 ve 0'a çeviriyoruz.
                ts_data['IsAnomaly'] = ts_data['IsAnomaly'].map({-1: 1, 1: 0})
            else:
                ts_data['IsAnomaly'] = 0
                
            results.append(ts_data)
            
        final_df = pd.concat(results, ignore_index=True)
        return final_df

    def run(self):
        print("\n--- Çok Kırılımlı (Multi-granularity) Anomali Tespiti Başlatılıyor ---")
        if not os.path.exists(self.processed_file):
            print("[HATA] Evrensel veri bulunamadı. Önce data_pipeline.py'yi çalıştırın.")
            return

        df = self.load_data()
        anomalies_df = self.detect_anomalies(df)
        
        detected = anomalies_df[anomalies_df['IsAnomaly'] == 1]
        
        anomalies_df.to_csv(self.results_file, index=False)
        
        print(f"\n[BAŞARILI] Makine Öğrenmesi analizi tamamlandı.")
        print(f"[*] Fatura kalemlerinde toplam {len(detected)} adet ANOMALİ tespit edildi!")
        print(f"[KAYIT] Sonuçlar şuraya kaydedildi: {self.results_file}")
        print("-------------------------------------------------------")

if __name__ == "__main__":
    detector = CloudAnomalyDetector()
    detector.run()
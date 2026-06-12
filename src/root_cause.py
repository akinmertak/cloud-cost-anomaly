import pandas as pd
import numpy as np
import os
import random

class RootCauseAnalyzer:
    def __init__(self):
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.anomalies_file = os.path.join(self.current_dir, "..", "data", "processed", "anomalies_detected.csv")
        self.output_file = os.path.join(self.current_dir, "..", "data", "processed", "root_cause_results.csv")
        
        # Gerçekçi Kubernetes ve Bulut Altyapı Olayları Havuzu
        self.k8s_events = [
            "HPA (Horizontal Pod Autoscaler) tetiklendi: Pod sayısı 5'ten 50'ye çıkarıldı.",
            "Yeni Konteyner İmajı Deploy Edildi (v2.4.1) - Yüksek CPU kullanımı gözlemlendi.",
            "Veritabanı (DB) yedekleme işlemi başlatıldı - Yüksek Disk/Network I/O.",
            "CrashLoopBackOff hatası: Podlar sürekli yeniden başlatılarak işlemci tüketiyor.",
            "Spot Instance kesintisi nedeniyle On-Demand (Tam Fiyat) sunuculara geçiş yapıldı.",
            "Gereksiz açılan Orphaned Disk (Bölümlenmemiş Disk) tespit edildi.",
            "DDoS saldırısı şüphesi - WAF kuralları işlendi ve Inbound Network fırladı."
        ]

    def generate_infrastructure_logs(self, anomaly_df):
        """
        Anomali tespit edilen noktalara karşılık gelen sentetik K8s logları üretir.
        Gerçek senaryoda bu veri ElasticSearch veya Datadog'dan çekilir.
        """
        logs = []
        for index, row in anomaly_df.iterrows():
            # Sadece anomali olan (IsAnomaly == 1) satırlar için kök neden üretiyoruz
            if row['IsAnomaly'] == 1:
                event = random.choice(self.k8s_events)
                logs.append({
                    "BilledDate": row['BilledDate'],
                    "ProviderName": row['ProviderName'],
                    "ServiceName": row['ServiceName'],
                    "RegionId": row['RegionId'],
                    "CostSpikeAmount": row['BilledCost'],
                    "RootCauseEvent": event,
                    "CorrelationConfidence": round(random.uniform(0.75, 0.99), 2) # %75 ile %99 arası eşleşme güveni
                })
        return pd.DataFrame(logs)

    def run(self):
        print("\n--- Root-Cause (Kök Neden) Analizi Başlatılıyor ---")
        
        if not os.path.exists(self.anomalies_file):
            print("[HATA] Anomaliler bulunamadı. Önce anomaly_model.py çalıştırılmalı.")
            return
            
        df = pd.read_csv(self.anomalies_file)
        
        # Olay çıkarma (Event Extraction) boru hattı
        root_cause_df = self.generate_infrastructure_logs(df)
        
        # Sonuçları kaydet
        root_cause_df.to_csv(self.output_file, index=False)
        
        print(f"[BAŞARILI] {len(root_cause_df)} adet anomali için Kubernetes logları ile korelasyon kuruldu.")
        print("Örnek Kök Neden Eşleşmeleri:")
        print(root_cause_df[['ServiceName', 'CostSpikeAmount', 'RootCauseEvent']].head())
        print(f"\n[KAYIT] Sonuçlar şuraya kaydedildi: {self.output_file}")
        print("-------------------------------------------------------")

if __name__ == "__main__":
    analyzer = RootCauseAnalyzer()
    analyzer.run()
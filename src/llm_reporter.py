import os
import pandas as pd
from groq import Groq
from dotenv import load_dotenv

# .env dosyasının tam yerini (src klasörünün içi) açıkça gösteriyoruz
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")
load_dotenv(dotenv_path=env_path)

class FinOpsReporter:
    def __init__(self):
        # 1. API Anahtarını al
        self.api_key = os.environ.get("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Lütfen .env dosyasına GROQ_API_KEY değişkenini ekleyin!")
        
        # 2. Groq istemcisini başlat
        self.client = Groq(api_key=self.api_key)
        
        # 3. Dosya yollarını tanımla (İşte hata aldığın yer burasıydı, geri getirdik)
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_cause_file = os.path.join(self.current_dir, "..", "data", "processed", "root_cause_results.csv")

    def generate_report(self, service_name, cost_spike, root_cause_event):
        """Groq (Llama 3) kullanarak tek bir anomali için yönetici raporu üretir."""
        
        prompt = f"""
        Sen kıdemli bir Cloud FinOps uzmanısın. Aşağıdaki bulut maliyet anomalisi ve altyapı logu verilerini kullanarak, 
        yönetimin okuyabileceği kısa, profesyonel ve aksiyon odaklı bir "Olay Raporu" (Incident Report) yaz.
        
        Veriler:
        - Etkilenen Servis: {service_name}
        - Maliyet Sıçraması: ${cost_spike:.2f}
        - Tespit Edilen Kök Neden: {root_cause_event}
        
        Lütfen raporu şu yapıda Türkçe olarak oluştur:
        1. Olay Özeti (1 cümle)
        2. Kök Neden Analizi (Teknik açıklama)
        3. Önerilen FinOps Aksiyonu (Maliyeti düşürmek için ne yapılmalı?)
        """

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama-3.1-8b-instant", 
                temperature=0.3, 
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Rapor üretilemedi: {str(e)}"

    def run_sample_report(self):
        """Test için en yüksek maliyetli anomaliyi bulup raporlar."""
        if not os.path.exists(self.root_cause_file):
            print(f"[HATA] Kök neden verisi bulunamadı: {self.root_cause_file}")
            return

        df = pd.read_csv(self.root_cause_file)
        if df.empty:
            print("[HATA] Veri seti boş.")
            return

        # En büyük maliyet sıçramasını bulalım
        max_anomaly = df.loc[df['CostSpikeAmount'].idxmax()]
        
        print("\n--- 🤖 Llama 3 FinOps Raporu Hazırlanıyor ---\n")
        print(f"Seçilen Anomali: {max_anomaly['ServiceName']} - ${max_anomaly['CostSpikeAmount']:.2f}")
        
        report = self.generate_report(
            service_name=max_anomaly['ServiceName'],
            cost_spike=max_anomaly['CostSpikeAmount'],
            root_cause_event=max_anomaly['RootCauseEvent']
        )
        
        print("\n--- 📄 ÜRETİLEN RAPOR ---")
        print(report)
        print("--------------------------\n")

if __name__ == "__main__":
    reporter = FinOpsReporter()
    reporter.run_sample_report()
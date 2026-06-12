import os
import requests
import pandas as pd

class RealDataFetcher:
    def __init__(self):
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.raw_dir = os.path.join(self.current_dir, "..", "data", "raw")
        os.makedirs(self.raw_dir, exist_ok=True)

    def fetch_aws_cur_sample(self):
        print("\n[INFO] AWS Well-Architected CUR Sample indiriliyor...")
        # AWS repo'sunun raw URL'si
        url = "https://raw.githubusercontent.com/awslabs/aws-well-architected-labs/master/static/Cost/200_4_Cost_and_Usage_Analysis/Code/example-cur.csv"
        file_path = os.path.join(self.raw_dir, "aws_real_cur_sample.csv")
        
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"[BAŞARILI] AWS verisi kaydedildi: {file_path}")
        except Exception as e:
            print(f"[HATA] AWS verisi indirilemedi: {e}")

    def fetch_azure_retail_prices(self):
        print("\n[INFO] Azure Retail Prices API'den veri çekiliyor...")
        url = "https://prices.azure.com/api/retail/prices?api-version=2021-10-01-preview"
        file_path = os.path.join(self.raw_dir, "azure_real_prices.csv")
        all_items = []
        
        try:
            # Sınırlandırma: Makale için yeterli olacak ilk 10 sayfayı (yaklaşık 1000 satır) çekiyoruz
            for i in range(10):
                response = requests.get(url).json()
                items = response.get('Items', [])
                all_items.extend(items)
                
                url = response.get('NextPageLink')
                if not url:
                    break
            
            df = pd.DataFrame(all_items)
            df.to_csv(file_path, index=False)
            print(f"[BAŞARILI] Azure fiyat verisi kaydedildi: {file_path}")
        except Exception as e:
            print(f"[HATA] Azure verisi çekilemedi: {e}")

    def run(self):
        self.fetch_aws_cur_sample()
        self.fetch_azure_retail_prices()
        print("\n--- Gerçek Veri Çekme İşlemi Tamamlandı ---")

if __name__ == "__main__":
    fetcher = RealDataFetcher()
    fetcher.run()
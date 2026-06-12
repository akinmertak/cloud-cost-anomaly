from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import os

# Yeni eklediğimiz LLM Raporlayıcıyı içe aktarıyoruz
from src.llm_reporter import FinOpsReporter

app = FastAPI(title="Cloud FinOps API")

# Next.js'in (localhost:3000) API'ye erişebilmesi için CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# LLM Motorunu API başlarken bir kez ayağa kaldırıyoruz
reporter_engine = FinOpsReporter()

# Next.js'ten gelecek rapor isteğinin veri modeli
class ReportRequest(BaseModel):
    serviceName: str
    costSpike: float
    rootCause: str

# --- YARDIMCI FONKSİYON ---
def load_results():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Artık root_cause dosyasını okuyoruz (Phase 1, Madde 3)
    file_path = os.path.join(current_dir, "..", "data", "processed", "root_cause_results.csv")
    if not os.path.exists(file_path):
        return pd.DataFrame()
    return pd.read_csv(file_path).fillna(0)


# --- API ENDPOINT'LERİ ---

@app.get("/api/anomalies")
def get_anomalies():
    """Tüm anomali ve kök neden loglarını Next.js tablosu için döndürür."""
    df = load_results()
    if df.empty:
        return {"error": "Veri bulunamadı."}
    return df.to_dict(orient="records")

@app.get("/api/summary")
def get_summary():
    """Dashboard'un en üstündeki 3'lü özet kartları için metrikleri hesaplar."""
    df = load_results()
    if df.empty:
        return {"totalCost": 0, "anomalyCount": 0, "anomalyCost": 0}
    
    # root_cause_results.csv'deki her satır zaten bir anomalidir.
    # Ayrıca maliyet sütunumuzun adı da CostSpikeAmount oldu.
    return {
        "totalCost": df['CostSpikeAmount'].sum(), # Tüm veri anomali olduğu için toplam ve anomali maliyeti aynı
        "anomalyCount": len(df),
        "anomalyCost": df['CostSpikeAmount'].sum()
    }

@app.post("/api/generate-report")
def generate_ai_report(request: ReportRequest):
    """Next.js'ten gelen anomali detaylarını Groq (Llama 3.1) modeline gönderir ve rapor döner."""
    try:
        report_text = reporter_engine.generate_report(
            service_name=request.serviceName,
            cost_spike=request.costSpike,
            root_cause_event=request.rootCause
        )
        return {"report": report_text}
    except Exception as e:
        return {"error": str(e)}
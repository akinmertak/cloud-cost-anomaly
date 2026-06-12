"use client";
import { useEffect, useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
  const [summary, setSummary] = useState({ totalCost: 0, anomalyCount: 0, anomalyCost: 0 });
  const [data, setData] = useState<any[]>([]);
  const [loadingReport, setLoadingReport] = useState(false);
  const [activeReport, setActiveReport] = useState<string | null>(null);
  const [selectedService, setSelectedService] = useState<string | null>(null);

  useEffect(() => {
    axios.get('http://127.0.0.1:8000/api/summary').then(res => setSummary(res.data));
    axios.get('http://127.0.0.1:8000/api/anomalies').then(res => {
      setData(res.data);
    });
  }, []);

  const handleGenerateReport = async (item: any) => {
    setLoadingReport(true);
    setActiveReport(null);
    setSelectedService(item.ServiceName);

    try {
      const response = await axios.post('http://127.0.0.1:8000/api/generate-report', {
        serviceName: item.ServiceName,
        // Backend'e gönderirken de güncel sütun adını (CostSpikeAmount) kullanıyoruz
        costSpike: item.CostSpikeAmount,
        rootCause: item.RootCauseEvent
      });
      setActiveReport(response.data.report);
    } catch (error) {
      setActiveReport("Rapor API'den çekilirken bir hata oluştu.");
    }
    setLoadingReport(false);
  };

  // Veritabanındaki tüm satırlar zaten anomali olduğu için doğrudan ilk 10'u listeliyoruz
  const anomaliesOnly = data.slice(0, 10);

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-3xl font-bold mb-8 text-gray-800">☁️ Cloud FinOps Anomaly Dashboard</h1>

      {/* Özet Kartları */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow border-l-4 border-blue-500">
          <h2 className="text-gray-500 text-sm font-semibold">Toplam İncelenen Fatura</h2>
          <p className="text-2xl font-bold text-gray-800">${summary.totalCost.toLocaleString(undefined, { minimumFractionDigits: 2 })}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow border-l-4 border-red-500">
          <h2 className="text-gray-500 text-sm font-semibold">Sistemdeki Toplam Anomali</h2>
          <p className="text-2xl font-bold text-red-600">{summary.anomalyCount} Adet</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow border-l-4 border-orange-500">
          <h2 className="text-gray-500 text-sm font-semibold">İsraf / Riskli Maliyet</h2>
          <p className="text-2xl font-bold text-orange-600">${summary.anomalyCost.toLocaleString(undefined, { minimumFractionDigits: 2 })}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Tablo ve Loglar (Sol Taraf) */}
        <div className="lg:col-span-2 bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4 text-gray-800">🚨 Kök Neden (Root-Cause) Logları</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full text-left text-sm text-gray-600">
              <thead className="bg-gray-100 text-gray-700">
                <tr>
                  <th className="py-3 px-4 rounded-tl-lg">Tarih</th>
                  <th className="py-3 px-4">Servis</th>
                  <th className="py-3 px-4">Sıçrama ($)</th>
                  <th className="py-3 px-4">Altyapı Olayı (Log)</th>
                  <th className="py-3 px-4 rounded-tr-lg">Aksiyon</th>
                </tr>
              </thead>
              <tbody>
                {anomaliesOnly.map((item, idx) => (
                  <tr key={idx} className="border-b hover:bg-gray-50">
                    <td className="py-3 px-4">{item.BilledDate?.split('T')[0]}</td>
                    <td className="py-3 px-4 font-semibold text-gray-800">{item.ServiceName}</td>
                    {/* BilledCost yerine CostSpikeAmount kullanıyoruz ve güvenlik için ? koyuyoruz */}
                    <td className="py-3 px-4 text-red-500 font-bold">{item.CostSpikeAmount?.toFixed(2)}</td>
                    <td className="py-3 px-4 truncate max-w-xs" title={item.RootCauseEvent}>{item.RootCauseEvent}</td>
                    <td className="py-3 px-4">
                      <button
                        onClick={() => handleGenerateReport(item)}
                        className="bg-indigo-600 hover:bg-indigo-700 text-white py-1 px-3 rounded text-xs transition duration-200"
                      >
                        Yapay Zeka Analizi
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Yapay Zeka Rapor Paneli (Sağ Taraf) */}
        <div className="bg-gray-900 text-white p-6 rounded-lg shadow flex flex-col">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            🤖 Llama 3.1 FinOps Uzmanı
          </h2>

          <div className="flex-grow bg-gray-800 p-4 rounded border border-gray-700 overflow-y-auto" style={{ maxHeight: '400px' }}>
            {loadingReport ? (
              <div className="flex flex-col items-center justify-center h-full text-gray-400">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white mb-4"></div>
                <p>{selectedService} için rapor üretiliyor...</p>
              </div>
            ) : activeReport ? (
              <div className="whitespace-pre-wrap text-sm leading-relaxed text-gray-200">
                {activeReport}
              </div>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500 text-sm text-center">
                Sol taraftaki tablodan bir anomali seçerek yapay zeka destekli FinOps analizini başlatabilirsiniz.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
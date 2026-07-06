import { useState } from 'react';
import { Play, FolderOpen, Globe, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';

// 1. Definição da Interface para aceitar as props do App.tsx
interface DownloaderProps {
  credentials: {
    username: string;
  };
}

export default function DownloaderScreen({ credentials }: DownloaderProps) {
  const [url, setUrl] = useState('');
  const [path, setPath] = useState('C:/Users/ferreira.yasmim/Downloads/DESTINO TESTE');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const iniciarDownload = async () => {
    setLoading(true);
    setResult(null);
    
    try {
      const response = await fetch('http://127.0.0.1:5001/api/download', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json' 
        },
        body: JSON.stringify({ 
          url, 
          pasta_destino: path,
          username: credentials.username // ✅ ENVIANDO O USUÁRIO LOGADO
        })
      });
      
      const data = await response.json();

      // Tratamento para o erro 403 ou outros erros da API
      if (!response.ok) {
        setResult({ 
          status: 'error', 
          message: data.detail || 'Erro na autorização ou processamento.' 
        });
      } else {
        setResult(data);
      }
      
    } catch (error) {
      setResult({ status: 'error', message: 'O servidor Python está desligado!' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-4xl font-black tracking-tight mb-2">Downloader</h2>
          <p className="opacity-50 font-medium">Extração massiva de documentos via API Holmes</p>
        </div>
      </div>

      <div className="grid gap-6 bg-white dark:bg-[#1a1b1e] p-8 rounded-3xl border border-gray-100 dark:border-gray-800 shadow-2xl">
        <div className="space-y-3">
          <label className="text-[10px] font-black uppercase tracking-widest opacity-40 flex items-center gap-2 ml-1">
            <Globe size={12} /> URL do Holmes (Filtro de Busca)
          </label>
          <input 
            type="text" 
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="w-full bg-gray-50 dark:bg-[#25262b] border border-gray-100 dark:border-gray-800 rounded-2xl px-5 py-4 text-sm focus:ring-4 ring-purple-500/10 outline-none transition-all placeholder:opacity-30"
            placeholder="https://magazineluiza.holmesdoc.com/#search/..."
          />
        </div>

        <div className="space-y-3">
          <label className="text-[10px] font-black uppercase tracking-widest opacity-40 flex items-center gap-2 ml-1">
            <FolderOpen size={12} /> Pasta de Destino (Local)
          </label>
          <input 
            type="text" 
            value={path}
            onChange={(e) => setPath(e.target.value)}
            className="w-full bg-gray-50 dark:bg-[#25262b] border border-gray-100 dark:border-gray-800 rounded-2xl px-5 py-4 text-sm focus:ring-4 ring-purple-500/10 outline-none transition-all font-mono"
          />
        </div>

        <button 
          onClick={iniciarDownload}
          disabled={loading || !url}
          className={`group relative flex items-center justify-center gap-3 py-5 rounded-2xl font-black text-sm uppercase tracking-widest transition-all
            ${loading 
              ? 'bg-gray-100 dark:bg-gray-800 text-gray-400 cursor-not-allowed' 
              : 'bg-holmes-light-accent dark:bg-holmes-dark-accent text-white hover:brightness-110 active:scale-[0.98] shadow-xl shadow-purple-500/20'}
          `}
        >
          {loading ? (
            <><Loader2 className="animate-spin" size={20} /> Processando Lotes...</>
          ) : (
            <><Play size={18} fill="currentColor" /> Iniciar Download em Massa</>
          )}
        </button>

        {result && (
          <div className={`mt-4 p-6 rounded-2xl flex items-center gap-4 border ${
            result.status === 'success' 
            ? 'bg-green-50 border-green-100 text-green-800 dark:bg-green-900/10 dark:border-green-900/30 dark:text-green-400' 
            : 'bg-red-50 border-red-100 text-red-800 dark:bg-red-900/10 dark:border-red-900/30 dark:text-red-400'
          }`}>
            {result.status === 'success' ? <CheckCircle2 size={24} /> : <AlertCircle size={24} />}
            <div className="flex-1">
              <p className="font-bold text-sm">{result.status === 'success' ? 'Tarefa Concluída' : 'Erro na Operação'}</p>
              <p className="text-xs opacity-80">
                {result.status === 'success' 
                  ? `Sucesso: ${result.resultado?.sucesso || 0} | Falhas: ${result.resultado?.erro || 0}`
                  : result.message}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
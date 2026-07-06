import { useState } from 'react';
import { Trash2, AlertTriangle, Play, Loader2, CheckCircle2 } from 'lucide-react';
import toast from 'react-hot-toast';

interface DeleterProps {
  credentials: { username: string; };
}

export default function DeleterScreen({ credentials }: DeleterProps) {
  const [url, setUrl] = useState('');
  const [confirmText, setConfirmText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleDeleter = async () => {
    if (confirmText !== 'DELETAR') {
      toast.error('Digite DELETAR para confirmar!');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch('http://127.0.0.1:5001/api/delete-mass', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          url, 
          username: credentials.username 
        }),
      });

      const data = await response.json();
      setResult(data);
      if (response.ok) toast.success('Processo de remoção finalizado!');
    } catch (err) {
      toast.error('Erro ao conectar com o backend.');
    } finally {
      setLoading(false);
      setConfirmText('');
    }
  };

  return (
    <div className="max-w-4xl space-y-8 animate-in fade-in duration-500">
      <div>
        <h2 className="text-4xl font-black text-red-600 dark:text-red-500 flex items-center gap-3">
          <Trash2 size={36} /> Deleter
        </h2>
        <p className="opacity-50 font-medium">Remoção em massa definitiva de documentos via Filtro.</p>
      </div>

      <div className="bg-red-50 dark:bg-red-900/10 border border-red-200 dark:border-red-900/30 p-6 rounded-2xl flex gap-4">
        <AlertTriangle className="text-red-600 shrink-0" size={24} />
        <div className="text-sm text-red-800 dark:text-red-300">
          <p className="font-bold uppercase tracking-tight">Zona de Perigo!</p>
          <p>Esta ação enviará os documentos filtrados para a lixeira do Holmes. Certifique-se de que o filtro de busca está correto antes de iniciar.</p>
        </div>
      </div>

      <div className="bg-white dark:bg-[#1a1b1e] p-8 rounded-3xl border border-gray-100 dark:border-gray-800 shadow-2xl space-y-6">
        <div className="space-y-3">
          <label className="text-[10px] font-black uppercase opacity-40 ml-1">Filtro do Holmes para Deleção</label>
          <input 
            type="text" 
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="w-full bg-gray-50 dark:bg-[#25262b] border border-gray-100 dark:border-gray-800 rounded-2xl px-5 py-4 text-sm outline-none focus:ring-4 ring-red-500/10 transition-all"
            placeholder="Cole a URL do filtro aqui..."
          />
        </div>

        <div className="space-y-3">
          <label className="text-[10px] font-black uppercase opacity-40 ml-1 text-red-500">Confirmação de Segurança</label>
          <input 
            type="text" 
            value={confirmText}
            onChange={(e) => setConfirmText(e.target.value)}
            className="w-full bg-red-50/30 dark:bg-red-900/5 border border-red-100 dark:border-red-900/20 rounded-2xl px-5 py-4 text-sm outline-none placeholder:text-red-300"
            placeholder="Digite DELETAR para habilitar"
          />
        </div>

        <button 
          onClick={handleDeleter}
          disabled={loading || !url || confirmText !== 'DELETAR'}
          className={`w-full py-5 rounded-2xl font-black text-sm uppercase tracking-widest transition-all flex justify-center items-center gap-3
            ${confirmText === 'DELETAR' && !loading
              ? 'bg-red-600 text-white hover:bg-red-700 shadow-xl shadow-red-500/20' 
              : 'bg-gray-100 dark:bg-gray-800 text-gray-400 cursor-not-allowed'}
          `}
        >
          {loading ? <Loader2 className="animate-spin" /> : <Play size={18} fill="currentColor" />}
          {loading ? 'Deletando do Holmes...' : 'Confirmar e Apagar'}
        </button>

        {result && (
           <div className="mt-4 p-6 rounded-2xl bg-gray-50 dark:bg-gray-800 flex items-center gap-4">
              <CheckCircle2 className="text-green-500" />
              <div>
                <p className="font-bold text-sm">Resultado da Limpeza</p>
                <p className="text-xs opacity-70">Sucesso: {result.resultado?.sucesso} | Erros: {result.resultado?.erro}</p>
              </div>
           </div>
        )}
      </div>
    </div>
  );
}
import { useState } from 'react';
import { Play, CheckCircle2, AlertTriangle, FileSpreadsheet, ServerCog, ArrowRightCircle } from 'lucide-react';

interface ConferenciaProps {
  username: string;
}

export default function ConferenciaScreen({ username }: ConferenciaProps) {
  const [status, setStatus] = useState<'idle' | 'running' | 'success' | 'error'>('idle');
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('Sistema pronto. Aguardando comando para iniciar a varredura...');

  const handleStart = async () => {
    setStatus('running');
    setProgress(0);
    setMessage('Iniciando comunicação com o servidor...');

    try {
      const response = await fetch('http://127.0.0.1:5001/api/run-task', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task: 'conference', username, password: '' })
      });

      if (!response.ok) throw new Error('Falha de conexão com o servidor da API.');

      const reader = response.body?.getReader();
      const decoder = new TextDecoder('utf-8');

      if (!reader) throw new Error('O seu navegador não suporta leitura em tempo real.');

      // Lê os pedacinhos que o Python envia pela rota de Streaming
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n').filter(Boolean);

        for (let line of lines) {
          try {
            const data = JSON.parse(line);
            setProgress(data.progresso);
            setMessage(data.message);

            if (data.status === 'success') setStatus('success');
            if (data.status === 'error') setStatus('error');
          } catch (e) {
            console.error("Erro ao ler JSON: ", e);
          }
        }
      }
    } catch (error: any) {
      setStatus('error');
      setMessage(error.message || 'Erro inesperado ao conectar.');
    }
  };

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto gap-6 animate-in fade-in duration-500">
      
      {/* Cabeçalho */}
      <div className="flex justify-between items-end mb-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white flex items-center gap-2">
            <FileSpreadsheet className="text-purple-600 dark:text-purple-400" />
            Conferência Automática
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Varredura do Google Sheets contra a base de dados do Holmes
          </p>
        </div>
      </div>

      {/* Card Principal */}
      <div className="bg-white dark:bg-[#1a1b1e] border border-gray-100 dark:border-gray-800 rounded-3xl shadow-sm p-8 md:p-12 text-center flex flex-col items-center justify-center min-h-[400px] relative overflow-hidden">
        
        {/* Fundo decorativo leve */}
        <div className="absolute top-0 left-0 w-full h-full flex justify-center items-center opacity-[0.03] pointer-events-none">
          <ServerCog size={400} />
        </div>

        {/* MÁQUINA DE ESTADOS VISUAL */}
        <div className="relative z-10 w-full max-w-lg mx-auto flex flex-col items-center">
          
          {status === 'idle' && (
            <>
              <div className="w-20 h-20 bg-gray-50 dark:bg-gray-800 rounded-full flex items-center justify-center mb-6 shadow-inner border border-gray-100 dark:border-gray-700">
                <FileSpreadsheet size={32} className="text-gray-400" />
              </div>
              <h3 className="text-xl font-bold text-gray-800 dark:text-gray-200 mb-2">Pronto para iniciar</h3>
              <p className="text-gray-500 dark:text-gray-400 mb-8 text-sm px-10">
                O robô fará a leitura linha por linha da planilha, contará os documentos no Holmes e preencherá as colunas automaticamente.
              </p>
              <button 
                onClick={handleStart}
                className="group flex items-center gap-3 bg-purple-600 hover:bg-purple-700 text-white px-8 py-4 rounded-xl font-bold text-lg shadow-lg shadow-purple-600/30 transition-all hover:-translate-y-1"
              >
                <Play size={20} className="fill-white" />
                Iniciar Varredura
                <ArrowRightCircle size={20} className="opacity-50 group-hover:opacity-100 group-hover:translate-x-1 transition-all" />
              </button>
            </>
          )}

          {status === 'running' && (
            <div className="w-full flex flex-col items-center animate-in zoom-in duration-300">
              <div className="relative mb-8">
                <div className="w-24 h-24 border-4 border-purple-100 dark:border-purple-900/30 rounded-full flex items-center justify-center">
                  <div className="text-2xl font-black text-purple-600 dark:text-purple-400">
                    {progress}%
                  </div>
                </div>
                {/* Spinner Circular animado em volta */}
                <svg className="absolute top-0 left-0 w-24 h-24 animate-spin-slow" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="48" fill="none" stroke="currentColor" strokeWidth="4" 
                    className="text-purple-600 dark:text-purple-500" strokeDasharray="300" strokeDashoffset="250" strokeLinecap="round" />
                </svg>
              </div>
              
              <h3 className="text-lg font-bold text-gray-800 dark:text-gray-200 mb-2">Processando dados...</h3>
              
              {/* Barra de Progresso Linear */}
              <div className="w-full bg-gray-100 dark:bg-gray-800 rounded-full h-3 mb-4 overflow-hidden border border-gray-200 dark:border-gray-700 shadow-inner">
                <div 
                  className="bg-purple-600 h-3 rounded-full transition-all duration-300 ease-out relative" 
                  style={{ width: `${progress}%` }}
                >
                  <div className="absolute top-0 left-0 w-full h-full bg-white/20 animate-pulse" />
                </div>
              </div>
              
              <p className="text-gray-500 dark:text-gray-400 text-sm font-medium animate-pulse">
                {message}
              </p>
            </div>
          )}

          {status === 'success' && (
            <div className="w-full flex flex-col items-center animate-in zoom-in duration-300">
              <div className="w-24 h-24 bg-green-100 dark:bg-green-900/30 rounded-full flex items-center justify-center mb-6 ring-4 ring-green-50 dark:ring-green-900/10">
                <CheckCircle2 size={48} className="text-green-600 dark:text-green-400" />
              </div>
              <h3 className="text-2xl font-bold text-gray-800 dark:text-gray-200 mb-2">Concluído!</h3>
              <p className="text-gray-500 dark:text-gray-400 mb-8 font-medium">
                {message}
              </p>
              <button 
                onClick={() => setStatus('idle')}
                className="bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 px-6 py-3 rounded-xl font-bold transition-colors"
              >
                Voltar para o início
              </button>
            </div>
          )}

          {status === 'error' && (
            <div className="w-full flex flex-col items-center animate-in zoom-in duration-300">
              <div className="w-24 h-24 bg-red-100 dark:bg-red-900/30 rounded-full flex items-center justify-center mb-6 ring-4 ring-red-50 dark:ring-red-900/10">
                <AlertTriangle size={48} className="text-red-600 dark:text-red-400" />
              </div>
              <h3 className="text-2xl font-bold text-gray-800 dark:text-gray-200 mb-2">Ops, algo deu errado.</h3>
              <p className="text-red-600 dark:text-red-400 mb-8 font-medium p-4 bg-red-50 dark:bg-red-900/20 rounded-lg w-full">
                {message}
              </p>
              <button 
                onClick={() => setStatus('idle')}
                className="bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 px-6 py-3 rounded-xl font-bold transition-colors"
              >
                Tentar Novamente
              </button>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
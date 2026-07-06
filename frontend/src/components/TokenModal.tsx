import { useState } from 'react';
import { KeyRound, Loader2, Link } from 'lucide-react'; // Adicionei o ícone Link

interface TokenModalProps {
  username: string;
  onTokenSuccess: () => void;
}

export function TokenModal({ username, onTokenSuccess }: TokenModalProps) {
  const [clientId, setClientId] = useState(''); // <-- Novo estado pro Client ID
  const [token, setToken] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!clientId || !token) {
      setError('Preencha o Client ID e o Token para continuar.');
      return;
    }

    setError('');
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:5001/api/save-token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // Agora o React envia os dois campos que o Python está esperando!
        body: JSON.stringify({ username, token, client_id: clientId }),
      });

      if (response.ok) {
        onTokenSuccess(); // Sucesso! Avisa o App para liberar a tela principal
      } else {
        setError('Erro ao salvar as credenciais no banco de dados.');
        setIsLoading(false);
      }
    } catch (err) {
      setError('⚠️ Falha ao comunicar com o servidor local.');
      setIsLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4 animate-in fade-in duration-300">
      <div className="w-full max-w-md rounded-2xl shadow-2xl overflow-hidden bg-white dark:bg-[#1a1b1e] border border-gray-200 dark:border-gray-800">
        
        <div className="p-8 text-center bg-gray-50 dark:bg-[#111215] border-b border-gray-100 dark:border-gray-800">
          <div className="mx-auto w-12 h-12 bg-blue-500 dark:bg-blue-600 rounded-xl flex items-center justify-center mb-4 shadow-lg shadow-blue-500/20">
            <KeyRound className="text-white" size={24} />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Configuração Inicial</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Olá, <b>{username}</b>! Insira suas chaves do Holmes para habilitar as automações.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="p-8 space-y-4">
          {error && (
            <div className="p-3 text-sm text-red-500 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-center animate-pulse">
              {error}
            </div>
          )}

          {/* --- NOVO CAMPO: CLIENT ID --- */}
          <div className="space-y-2">
            <label className="text-xs font-bold uppercase text-gray-500 dark:text-gray-400 ml-1">Client ID</label>
            <div className="relative">
              <Link className="absolute left-3 top-3 text-gray-400" size={18} />
              <input 
                type="text"
                value={clientId}
                onChange={(e) => setClientId(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-lg border outline-none transition-all
                bg-gray-50 border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20
                dark:bg-[#25262b] dark:border-gray-700 dark:text-white dark:focus:border-blue-500"
                placeholder="ex: magazine"
                autoFocus
              />
            </div>
          </div>

          {/* --- CAMPO DO TOKEN --- */}
          <div className="space-y-2">
            <label className="text-xs font-bold uppercase text-gray-500 dark:text-gray-400 ml-1">Token (Access Token)</label>
            <div className="relative">
              <KeyRound className="absolute left-3 top-3 text-gray-400" size={18} />
              <input 
                type="password"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-lg border outline-none transition-all
                bg-gray-50 border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20
                dark:bg-[#25262b] dark:border-gray-700 dark:text-white dark:focus:border-blue-500"
                placeholder="Cole seu token aqui..."
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-3 px-4 mt-4 bg-blue-500 dark:bg-blue-600 
            text-white font-bold rounded-lg shadow-lg hover:brightness-110 active:scale-[0.98] 
            transition-all disabled:opacity-70 disabled:cursor-not-allowed flex justify-center items-center gap-2"
          >
            {isLoading ? (
              <><Loader2 size={20} className="animate-spin" /> Salvando...</>
            ) : (
              'Validar e Entrar'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
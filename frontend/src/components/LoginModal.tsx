import { useState } from 'react';
import { Lock, User, Loader2 } from 'lucide-react';

interface LoginModalProps {
  onLoginSuccess: (username: string, hasToken: boolean) => void;
}

export function LoginModal({ onLoginSuccess }: LoginModalProps) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!username || !password) {
      setError('Preencha usuário e senha para continuar.');
      return;
    }

    setError('');
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:5001/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      });

      const data = await response.json();

      if (response.ok) {
        // Sucesso: Python retornou 200
        setIsLoading(false);
        // data.username e data.hasToken vêm do dicionário do Python
        onLoginSuccess(data.username, data.hasToken); 
      } else {
        // Erro: Python retornou 401 ou 400
        setIsLoading(false);
        setError(data.detail || 'Usuário ou senha incorretos.');
      }
    } catch (err) {
      setIsLoading(false);
      setError('⚠️ Falha ao comunicar com o servidor local.');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <div className="w-full max-w-md rounded-2xl shadow-2xl bg-white dark:bg-[#1a1b1e] border border-gray-200 dark:border-gray-800">
        <div className="p-8 text-center bg-gray-50 dark:bg-[#111215] border-b border-gray-100 dark:border-gray-800 rounded-t-2xl">
          <div className="mx-auto w-12 h-12 bg-purple-600 rounded-xl flex items-center justify-center mb-4 shadow-lg">
            <Lock className="text-white" size={24} />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Acesso Restrito</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Identifique-se para acessar o Holmes.</p>
        </div>

        <form onSubmit={handleSubmit} className="p-8 space-y-4">
          {error && (
            <div className="p-3 text-sm text-red-500 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-center">
              {error}
            </div>
          )}

          <div className="space-y-2">
            <label className="text-xs font-bold uppercase text-gray-500">Usuário</label>
            <div className="relative">
              <User className="absolute left-3 top-3 text-gray-400" size={18} />
              <input 
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-lg border bg-gray-50 dark:bg-[#25262b] dark:text-white outline-none focus:ring-2 focus:ring-purple-500/20"
                placeholder="ex: yasmim.admin"
                autoFocus
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-bold uppercase text-gray-500">Senha</label>
            <div className="relative">
              <Lock className="absolute left-3 top-3 text-gray-400" size={18} />
              <input 
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-lg border bg-gray-50 dark:bg-[#25262b] dark:text-white outline-none focus:ring-2 focus:ring-purple-500/20"
                placeholder="••••••••"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-3 bg-purple-600 text-white font-bold rounded-lg shadow-lg hover:bg-purple-700 transition-all disabled:opacity-70 flex justify-center items-center gap-2"
          >
            {isLoading ? <Loader2 size={20} className="animate-spin" /> : 'Entrar no Sistema'}
          </button>
        </form>
      </div>
    </div>
  );
}
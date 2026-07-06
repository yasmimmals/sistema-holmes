import { useState, useEffect } from 'react';
import { LayoutDashboard, Download, Trash2, Moon, Sun, LogOut, CheckCircle, Library, History, DollarSign } from 'lucide-react';
import ConferenciaScreen from './screens/ConferenciaScreen';
import DownloaderScreen from './screens/DownloaderScreen';
import HistoricoScreen from './screens/HistoricoScreen';
import FinanceiroScreen from './screens/FinanceiroScreen';
import { LoginModal } from './components/LoginModal';
import { TokenModal } from './components/TokenModal'; 
import DeleterScreen from "./screens/DeleterScreen"; 

// Removemos a 'auditoria' daqui
type ScreenType = 'conferencia' | 'downloader' | 'historico' | 'deleter' | 'financeiro';

function App() {
  const [currentScreen, setCurrentScreen] = useState<ScreenType>('conferencia');
  const [isDarkMode, setIsDarkMode] = useState(true);
  
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [showTokenModal, setShowTokenModal] = useState(false);
  const [currentUser, setCurrentUser] = useState('');
  
  const [credentials, setCredentials] = useState({ username: '', password: '' });
  const [showSuccessToast, setShowSuccessToast] = useState(false);

  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);

  const handleLoginSuccess = (user: string, hasToken: boolean) => {
    setCurrentUser(user);
    setCredentials({ username: user, password: '***' }); 
    
    if (hasToken) {
      liberarAcessoApp();
    } else {
      setShowTokenModal(true);
    }
  };

  const handleTokenSuccess = () => {
    setShowTokenModal(false);
    liberarAcessoApp();
  };

  const liberarAcessoApp = () => {
    setIsAuthenticated(true);
    setShowSuccessToast(true);
    setTimeout(() => setShowSuccessToast(false), 3000);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setShowTokenModal(false);
    setCurrentUser('');
    setCredentials({ username: '', password: '' });
    setShowSuccessToast(false);
  };

  return (
    <div className="flex h-screen w-full overflow-hidden transition-colors duration-300
      bg-holmes-light-bg text-holmes-light-text 
      dark:bg-holmes-dark-bg dark:text-holmes-dark-text font-sans relative">
      
      {!isAuthenticated && !showTokenModal && (
        <LoginModal onLoginSuccess={handleLoginSuccess} />
      )}

      {!isAuthenticated && showTokenModal && (
        <TokenModal username={currentUser} onTokenSuccess={handleTokenSuccess} />
      )}

      {showSuccessToast && (
        <div className="fixed top-10 right-10 z-50 animate-bounce">
          <div className="flex items-center gap-3 px-6 py-4 rounded-xl shadow-2xl border 
            bg-white border-green-200 text-green-800
            dark:bg-[#1a1b1e] dark:border-green-900 dark:text-green-400">
            <CheckCircle size={24} className="text-green-500" />
            <div>
              <h4 className="font-bold text-sm">Autenticado</h4>
              <p className="text-xs opacity-90">Acesso liberado com sucesso!</p>
            </div>
          </div>
        </div>
      )}

      <aside className="w-72 shrink-0 flex flex-col h-full border-r shadow-xl z-10 transition-colors duration-300
        border-gray-200 bg-holmes-light-sidebar 
        dark:border-gray-800 dark:bg-holmes-dark-sidebar">
        
        <div className="p-8 shrink-0 flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-holmes-light-accent dark:bg-holmes-dark-accent text-white shadow-lg shadow-purple-500/20">
            <Library size={26} strokeWidth={2.5} />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight leading-none">Holmes</h1>
            <span className="text-xs font-semibold opacity-50 tracking-widest">App</span>
          </div>
        </div>

        {isAuthenticated && (
          <div className="px-6 pb-4 mb-2 shrink-0 border-b border-gray-100 dark:border-gray-800">
             <p className="text-xs uppercase font-bold opacity-50 mb-1">Operador</p>
             <p className="text-sm font-medium truncate text-holmes-light-accent dark:text-holmes-dark-accent">
               {currentUser}
             </p>
          </div>
        )}

        <nav className="flex-1 px-6 space-y-2 pt-4 overflow-y-auto custom-scrollbar">
          <NavButton 
            active={currentScreen === 'conferencia'} 
            onClick={() => setCurrentScreen('conferencia')}
            icon={<LayoutDashboard size={20} />}
            label="Conferência"
          />
          <NavButton 
            active={currentScreen === 'downloader'} 
            onClick={() => setCurrentScreen('downloader')}
            icon={<Download size={20} />}
            label="Downloader"
          />
          <NavButton 
            active={currentScreen === 'historico'} 
            onClick={() => setCurrentScreen('historico')}
            icon={<History size={20} />}
            label="Histórico"
          />
          <NavButton 
            active={currentScreen === 'financeiro'} 
            onClick={() => setCurrentScreen('financeiro')}
            icon={<DollarSign size={20} />}
            label="Financeiro"
          />
          <NavButton 
            active={currentScreen === 'deleter'} 
            onClick={() => setCurrentScreen('deleter')}
            icon={<Trash2 size={20} />}
            label="Deleter"
          />
        </nav>

        <div className="p-6 space-y-3 shrink-0 mt-auto border-t border-gray-100 dark:border-gray-800">
          <button 
            onClick={() => setIsDarkMode(!isDarkMode)}
            className="w-full flex items-center justify-center gap-2 py-2 text-sm rounded-md border 
            border-gray-200 hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800 transition-colors">
            {isDarkMode ? <Sun size={16} /> : <Moon size={16} />}
            {isDarkMode ? 'Tema Claro' : 'Tema Escuro'}
          </button>
          
          <button 
             onClick={handleLogout}
             className="w-full flex items-center justify-center gap-2 py-2 text-xs text-red-500 hover:bg-red-50 dark:hover:bg-red-900/10 rounded-md transition-colors">
             <LogOut size={14} /> Sair
          </button>

          <div className="text-xs opacity-40 text-center pt-2">
            <p>Desenvolvido por</p>
            <p className="font-bold text-holmes-light-accent dark:text-holmes-dark-accent mt-1">
              Yasmim Alves Ferreira
            </p>
          </div>
        </div>
      </aside>

      <main className="flex-1 overflow-hidden flex flex-col relative">
        <div className="h-8 w-full shrink-0" style={{ WebkitAppRegion: 'drag' } as any} /> 
        
        <div className="flex-1 p-6 md:p-10 overflow-y-auto custom-scrollbar">
           {currentScreen === 'conferencia'}
           {currentScreen === 'conferencia' && <ConferenciaScreen username={currentUser} />}
           {currentScreen === 'downloader' && <DownloaderScreen credentials={credentials} />}
           {currentScreen === 'historico' && <HistoricoScreen />}
           {currentScreen === 'financeiro' && <FinanceiroScreen />}
           {currentScreen === 'deleter' && <DeleterScreen credentials={credentials} />}
        </div>
      </main>
    </div>
  );
}

const NavButton = ({ active, onClick, icon, label }: any) => (
  <button
    onClick={onClick}
    className={`w-full flex items-center gap-4 px-4 py-3 rounded-xl text-sm font-bold transition-all duration-200
      ${active 
        ? 'bg-holmes-light-accent text-purple-900 shadow-md translate-x-1 dark:bg-holmes-dark-accent dark:text-white' 
        : 'text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800'
      }`}
  >
    {icon}
    {label}
  </button>
);

export default App;
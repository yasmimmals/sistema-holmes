import { useState, useEffect } from 'react';
import { History, RefreshCcw, AlertTriangle, ShieldCheck, FileText, Clock, User, Activity, CheckCircle2 } from 'lucide-react';

interface ConferenciaLog {
  id: number;
  data: string;
  username: string;
  natureza: string;
  mes_ano: string;
  qtd: number;
}

interface AuditoriaLog {
  id: number;
  data: string;
  username: string;
  acao: string;
  detalhes: string;
}

type TabType = 'conferencia' | 'auditoria';

const HistoricoScreen = () => {
  const [activeTab, setActiveTab] = useState<TabType>('conferencia');
  
  // Estados para as duas listas
  const [logsConferencia, setLogsConferencia] = useState<ConferenciaLog[]>([]);
  const [logsAuditoria, setLogsAuditoria] = useState<AuditoriaLog[]>([]);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const carregarDados = async () => {
    setLoading(true);
    setError('');
    try {
      // Carrega Histórico de Conferência
      const resConf = await fetch('http://127.0.0.1:5001/api/historico');
      const jsonConf = await resConf.json();
      if (jsonConf.dados) {
        setLogsConferencia(jsonConf.dados.map((item: any[]) => ({
          id: item[0], data: item[1], username: item[2], natureza: item[3], mes_ano: item[4], qtd: item[5]
        })));
      }

      // Carrega Auditoria de Segurança
      const resAud = await fetch('http://127.0.0.1:5001/api/auditoria');
      const jsonAud = await resAud.json();
      if (jsonAud.dados) {
        setLogsAuditoria(jsonAud.dados.map((item: any[]) => ({
          id: item[0], data: item[1], username: item[2], acao: item[3], detalhes: item[4]
        })));
      }
    } catch (err: any) {
      setError('Erro ao carregar o histórico do servidor.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    carregarDados();
  }, []);

  const formatarData = (dataStr: string) => {
    if (!dataStr) return '';
    const dataObj = new Date(dataStr);
    return dataObj.toLocaleString('pt-BR', { 
      day: '2-digit', month: '2-digit', year: 'numeric', 
      hour: '2-digit', minute: '2-digit' 
    });
  };

  const getCorAcao = (acao: string) => {
    const acaoUpper = acao.toUpperCase();
    if (acaoUpper.includes('LOGIN')) return 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400';
    if (acaoUpper.includes('DELE')) return 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400';
    if (acaoUpper.includes('DOWN')) return 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400';
    if (acaoUpper.includes('CONF')) return 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400';
    if (acaoUpper.includes('CADAS')) return 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400';
    return 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400';
  };

  return (
    <div className="flex flex-col h-full max-w-6xl mx-auto gap-6 animate-in fade-in duration-500">
      
      {/* Cabeçalho */}
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4 mb-2">
        <div>
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white flex items-center gap-2">
            <History className="text-blue-600 dark:text-blue-400" />
            Central de Histórico e Logs
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Acompanhe o processamento de planilhas e a auditoria de segurança
          </p>
        </div>
        <button 
          onClick={carregarDados}
          disabled={loading}
          className="flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-sm font-semibold rounded-lg transition-colors w-full sm:w-auto"
        >
          <RefreshCcw size={16} className={loading ? "animate-spin" : ""} />
          Atualizar Dados
        </button>
      </div>

      {error && (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 text-red-600 rounded-xl flex items-center gap-3">
          <AlertTriangle size={20} className="shrink-0" /> {error}
        </div>
      )}

      {/* ABAS (TABS) */}
      <div className="flex gap-4 border-b border-gray-200 dark:border-gray-800">
        <button
          onClick={() => setActiveTab('conferencia')}
          className={`pb-3 px-4 text-sm font-bold flex items-center gap-2 transition-colors relative ${
            activeTab === 'conferencia' 
              ? 'text-purple-600 dark:text-purple-400' 
              : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
          }`}
        >
          <FileText size={18} />
          Conferências do Robô
          {activeTab === 'conferencia' && (
            <div className="absolute bottom-0 left-0 w-full h-1 bg-purple-600 dark:bg-purple-400 rounded-t-full" />
          )}
        </button>
        
        <button
          onClick={() => setActiveTab('auditoria')}
          className={`pb-3 px-4 text-sm font-bold flex items-center gap-2 transition-colors relative ${
            activeTab === 'auditoria' 
              ? 'text-indigo-600 dark:text-indigo-400' 
              : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
          }`}
        >
          <ShieldCheck size={18} />
          Auditoria de Segurança
          {activeTab === 'auditoria' && (
            <div className="absolute bottom-0 left-0 w-full h-1 bg-indigo-600 dark:bg-indigo-400 rounded-t-full" />
          )}
        </button>
      </div>

      {/* ÁREA DA TABELA */}
      <div className="bg-white dark:bg-[#1a1b1e] border border-gray-100 dark:border-gray-800 rounded-2xl shadow-sm overflow-hidden flex-1 flex flex-col">
        <div className="overflow-x-auto flex-1 custom-scrollbar">
          <table className="w-full text-left text-sm">
            <thead className="bg-gray-50 dark:bg-[#25262b] text-gray-500 dark:text-gray-400 sticky top-0 z-10 shadow-sm">
              
              {/* Cabeçalho dinâmico baseado na Aba */}
              {activeTab === 'conferencia' ? (
                <tr>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><Clock size={16} /> Data</div></th>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><User size={16} /> Operador</div></th>
                  <th className="px-6 py-4 font-semibold w-full"><div className="flex items-center gap-2"><FileText size={16} /> Natureza</div></th>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap">Referência</th>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><CheckCircle2 size={16} /> Quantidade</div></th>
                </tr>
              ) : (
                <tr>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><Clock size={16} /> Data / Hora</div></th>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><User size={16} /> Usuário</div></th>
                  <th className="px-6 py-4 font-semibold whitespace-nowrap"><div className="flex items-center gap-2"><Activity size={16} /> Ação</div></th>
                  <th className="px-6 py-4 font-semibold w-full"><div className="flex items-center gap-2"><FileText size={16} /> Detalhes</div></th>
                </tr>
              )}
            </thead>
            
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-6 py-10 text-center text-gray-400">
                    <RefreshCcw size={24} className="animate-spin mx-auto mb-2 opacity-50" />
                    Buscando dados no servidor...
                  </td>
                </tr>
              ) : activeTab === 'conferencia' ? (
                /* --- LINHAS DA CONFERÊNCIA --- */
                logsConferencia.length === 0 ? (
                  <tr><td colSpan={5} className="px-6 py-10 text-center text-gray-400">Nenhuma conferência registrada.</td></tr>
                ) : (
                  logsConferencia.map((log) => (
                    <tr key={log.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-gray-500">{formatarData(log.data)}</td>
                      <td className="px-6 py-4 whitespace-nowrap font-medium text-gray-900 dark:text-white">{log.username}</td>
                      <td className="px-6 py-4 font-medium text-purple-600 dark:text-purple-400">{log.natureza}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-gray-500">{log.mes_ano}</td>
                      <td className="px-6 py-4 whitespace-nowrap font-bold">{log.qtd.toLocaleString('pt-BR')}</td>
                    </tr>
                  ))
                )
              ) : (
                /* --- LINHAS DA AUDITORIA --- */
                logsAuditoria.length === 0 ? (
                  <tr><td colSpan={4} className="px-6 py-10 text-center text-gray-400">Nenhum registro de segurança.</td></tr>
                ) : (
                  logsAuditoria.map((log) => (
                    <tr key={log.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-gray-500">{formatarData(log.data)}</td>
                      <td className="px-6 py-4 whitespace-nowrap font-medium text-gray-900 dark:text-white">{log.username}</td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-3 py-1 rounded-full text-xs font-bold ${getCorAcao(log.acao)}`}>
                          {log.acao}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-gray-500 dark:text-gray-400">{log.detalhes}</td>
                    </tr>
                  ))
                )
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default HistoricoScreen;
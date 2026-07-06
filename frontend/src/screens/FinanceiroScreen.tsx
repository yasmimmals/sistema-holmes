import { useState, useEffect } from 'react';
import { DollarSign, FileText, TrendingUp, AlertTriangle, RefreshCcw, Trophy, Download, CalendarDays, TrendingDown } from 'lucide-react';
import jsPDF from 'jspdf'; // <-- Usando apenas o gerador oficial de PDF

interface FinanceiroData {
  status: string;
  mes_referencia: string;
  total_documentos: number;
  faixa_nome: string;
  valor_mensal: number;
  limite_faixa: number;
  falta_para_proxima: number;
  natureza_campea?: string;
  natureza_campea_qtd?: number;
  projecao_documentos: number;
  projecao_valor: number;
  projecao_faixa: string;
}

const FinanceiroScreen = () => {
  const [data, setData] = useState<FinanceiroData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const carregarDados = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await fetch('http://127.0.0.1:5001/api/financeiro');
      if (!response.ok) throw new Error('Falha ao carregar dados financeiros.');
      const json = await response.json();
      setData(json);
    } catch (err: any) {
      setError(err.message || 'Erro de conexão com o servidor.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    carregarDados();
  }, []);

  // 🔥 NOVO GERADOR DE RELATÓRIO OFICIAL EM PDF
  const exportarPDF = () => {
    if (!data) return;
    
    const doc = new jsPDF('p', 'mm', 'a4');
    
    // Título e Cabeçalho
    doc.setFont("helvetica", "bold");
    doc.setFontSize(22);
    doc.setTextColor(40, 40, 40);
    doc.text("Relatório Executivo - Holmes", 20, 25);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);
    doc.setTextColor(100, 100, 100);
    doc.text(`Referência: Mês ${data.mes_referencia}`, 20, 33);
    doc.text(`Data de Geração: ${new Date().toLocaleDateString('pt-BR')} às ${new Date().toLocaleTimeString('pt-BR')}`, 20, 39);

    doc.setDrawColor(200, 200, 200);
    doc.line(20, 45, 190, 45); // Linha divisória

    // Bloco 1: Consumo Atual
    doc.setFont("helvetica", "bold");
    doc.setFontSize(14);
    doc.setTextColor(0, 0, 0);
    doc.text("1. Resumo de Consumo Atual", 20, 58);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    doc.setTextColor(60, 60, 60);
    doc.text(`Total de Documentos Validados: ${data.total_documentos.toLocaleString('pt-BR')}`, 25, 68);
    doc.text(`Faixa de Preço Atingida: ${data.faixa_nome}`, 25, 76);
    doc.text(`Fatura Parcial Estimada: R$ ${data.valor_mensal.toLocaleString('pt-BR', {minimumFractionDigits: 2})}`, 25, 84);

    // Bloco 2: Projeções
    doc.setFont("helvetica", "bold");
    doc.setFontSize(14);
    doc.setTextColor(0, 0, 0);
    doc.text("2. Projeção Matemática para o Fim do Mês", 20, 102);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    doc.setTextColor(60, 60, 60);
    doc.text(`Estimativa de Volume Final: ${data.projecao_documentos.toLocaleString('pt-BR')} documentos`, 25, 112);
    doc.text(`Previsão de Faixa Final: ${data.projecao_faixa}`, 25, 120);
    doc.text(`Previsão de Fatura (Fim do Mês): R$ ${data.projecao_valor.toLocaleString('pt-BR', {minimumFractionDigits: 2})}`, 25, 128);

    // Bloco 3: Operacional
    doc.setFont("helvetica", "bold");
    doc.setFontSize(14);
    doc.setTextColor(0, 0, 0);
    doc.text("3. Indicadores Operacionais", 20, 146);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    doc.setTextColor(60, 60, 60);
    doc.text(`Natureza com maior volume: ${data.natureza_campea || "Sem dados"}`, 25, 156);
    doc.text(`Quantidade processada da campeã: ${(data.natureza_campea_qtd || 0).toLocaleString('pt-BR')} documentos`, 25, 164);
    doc.text(`Margem de segurança para próxima faixa: Falta(m) ${(data.falta_para_proxima || 0).toLocaleString('pt-BR')} doc(s)`, 25, 172);

    // Rodapé
    doc.line(20, 275, 190, 275);
    doc.setFontSize(9);
    doc.setTextColor(150, 150, 150);
    doc.text("Este é um documento gerado automaticamente pelo sistema Holmes App.", 20, 282);
    doc.text("Gestão de Documentos - Magazine Luiza", 20, 287);

    // Salva o arquivo
    doc.save(`Relatorio_Holmes_${data.mes_referencia.replace('/', '_')}.pdf`);
  };

  const percentual = data && data.limite_faixa ? ((data.total_documentos / data.limite_faixa) * 100).toFixed(1) : '0';
  const diferencaProjecao = data ? data.projecao_valor - data.valor_mensal : 0;

  return (
    <div className="flex flex-col h-full max-w-5xl mx-auto gap-6 animate-in fade-in duration-500">
      
      {/* Cabeçalho */}
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4 mb-2">
        <div>
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white flex items-center gap-2">
            <DollarSign className="text-green-600 dark:text-green-400" />
            Painel Executivo Holmes
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Análise de custos e projeção de faturamento
          </p>
        </div>
        
        <div className="flex gap-2 w-full sm:w-auto">
          <button 
            onClick={carregarDados}
            disabled={loading}
            className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-sm font-semibold rounded-lg transition-colors"
          >
            <RefreshCcw size={16} className={loading ? "animate-spin" : ""} />
            Atualizar
          </button>
          
          <button 
            onClick={exportarPDF}
            disabled={loading || !data}
            className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white text-sm font-semibold rounded-lg transition-colors disabled:opacity-50"
          >
            <Download size={16} />
            Baixar Relatório
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 text-red-600 rounded-xl flex items-center gap-3">
          <AlertTriangle size={20} className="shrink-0" /> {error}
        </div>
      )}

      {loading && !data ? (
        <div className="flex-1 flex justify-center items-center py-20">
          <div className="animate-pulse flex flex-col items-center gap-4 text-gray-400">
            <RefreshCcw size={32} className="animate-spin" />
            <p>Calculando projeções...</p>
          </div>
        </div>
      ) : data ? (
        <div className="space-y-6 pb-10">
          
          {/* GRID 1: CARDS SUPERIORES */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <div className="p-6 bg-white dark:bg-[#1a1b1e] border border-gray-100 dark:border-gray-800 rounded-2xl shadow-sm">
              <div className="flex items-center gap-2 text-gray-500 mb-4">
                <FileText size={18} className="text-blue-500" />
                <h3 className="font-bold text-xs uppercase tracking-wider">Consumo ({data.mes_referencia})</h3>
              </div>
              <p className="text-4xl font-black text-gray-900 dark:text-white">
                {data.total_documentos?.toLocaleString('pt-BR') || '0'}
              </p>
              <p className="text-xs text-gray-400 mt-2">{data.faixa_nome}</p>
            </div>

            <div className="p-6 bg-white dark:bg-[#1a1b1e] border border-gray-100 dark:border-gray-800 rounded-2xl shadow-sm border-l-4 border-l-green-500">
              <div className="flex items-center gap-2 text-gray-500 mb-4">
                <DollarSign size={18} className="text-green-500" />
                <h3 className="font-bold text-xs uppercase tracking-wider">Fatura Parcial</h3>
              </div>
              <p className="text-4xl font-black text-green-600 dark:text-green-400">
                {new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(data.valor_mensal || 0)}
              </p>
              <p className="text-xs text-gray-400 mt-2">Valor atual calculado</p>
            </div>

            <div className="p-6 bg-gradient-to-br from-yellow-500/10 to-orange-500/10 dark:from-yellow-500/5 dark:to-orange-500/5 border border-yellow-200 dark:border-yellow-900/30 rounded-2xl shadow-sm relative overflow-hidden">
              <Trophy className="absolute -right-4 -bottom-4 text-yellow-500/20" size={100} />
              <div className="flex items-center gap-3 text-yellow-700 dark:text-yellow-500 mb-4 relative z-10">
                <Trophy size={18} className="shrink-0" />
                <h3 className="font-bold text-xs uppercase tracking-wider">Natureza Campeã</h3>
              </div>
              <p className="text-2xl font-bold text-gray-900 dark:text-white leading-tight relative z-10">
                {data.natureza_campea || "Sem dados"}
              </p>
              <p className="text-sm font-medium text-yellow-700 dark:text-yellow-500 mt-2 relative z-10">
                {(data.natureza_campea_qtd || 0).toLocaleString('pt-BR')} documentos
              </p>
            </div>

          </div>

          {/* GRID 2: PROJEÇÃO E BARRA */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            
            {/* Bloco de Projeção */}
            <div className="p-8 bg-gradient-to-br from-purple-600 to-indigo-700 text-white rounded-2xl shadow-lg relative overflow-hidden flex flex-col justify-center">
              <div className="absolute -right-10 -bottom-10 opacity-10">
                <CalendarDays size={200} />
              </div>
              <div className="relative z-10">
                <div className="flex items-center gap-2 text-purple-100 mb-4">
                  <TrendingUp size={20} />
                  <h3 className="font-bold text-sm uppercase tracking-wider">Projeção Matemática de Fechamento</h3>
                </div>
                <p className="text-5xl font-black mb-2">
                  {new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(data.projecao_valor || 0)}
                </p>
                
                {diferencaProjecao > 0 ? (
                  <span className="inline-flex items-center gap-2 px-3 py-1.5 bg-red-500/30 text-red-100 rounded-md text-sm font-bold mt-2">
                    <TrendingUp size={16} /> Alerta: Projeção aponta salto para {data.projecao_faixa}
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-2 px-3 py-1.5 bg-green-500/30 text-green-100 rounded-md text-sm font-bold mt-2">
                    <TrendingDown size={16} /> Tendência positiva: Manterá a faixa atual
                  </span>
                )}
                
                <p className="text-sm text-purple-200 mt-6 font-medium">
                  Volume final estimado: {data.projecao_documentos.toLocaleString('pt-BR')} documentos processados.
                </p>
              </div>
            </div>

            {/* Bloco de Progresso */}
            <div className="p-8 bg-white dark:bg-[#1a1b1e] border border-gray-100 dark:border-gray-800 rounded-2xl shadow-sm flex flex-col justify-center">
              <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center mb-6 gap-2">
                <h3 className="text-lg font-bold text-gray-900 dark:text-white">Consumo do Limite</h3>
                <span className="px-3 py-1 bg-gray-100 dark:bg-gray-800 rounded-full text-xs font-bold text-gray-500 w-fit">
                  {percentual}% Utilizado
                </span>
              </div>
              
              <div className="relative h-6 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden mb-4">
                <div 
                  className={`absolute top-0 left-0 h-full transition-all duration-1000 ease-out ${(data.falta_para_proxima || 0) <= 1000 ? 'bg-red-500' : 'bg-blue-600'}`}
                  style={{ width: `${percentual}%` }}
                />
              </div>
              
              <div className="flex flex-wrap justify-between items-center text-sm gap-2">
                <span className="text-gray-400 font-medium shrink-0">Início</span>
                
                <div className="text-center flex-1 mx-2">
                  {(data.falta_para_proxima || 0) <= 1000 ? (
                    <span className="text-red-500 font-bold animate-pulse flex items-center justify-center gap-2">
                      <AlertTriangle size={16} /> Perigo: {(data.falta_para_proxima || 0).toLocaleString('pt-BR')} docs restantes!
                    </span>
                  ) : (
                    <span className="text-gray-500">
                      Margem: <b>{(data.falta_para_proxima || 0).toLocaleString('pt-BR')}</b> para o próximo limite.
                    </span>
                  )}
                </div>

                <span className="text-gray-400 font-medium shrink-0">{(data.limite_faixa || 0).toLocaleString('pt-BR')}</span>
              </div>
            </div>

          </div>

        </div>
      ) : null}
    </div>
  );
};

export default FinanceiroScreen;
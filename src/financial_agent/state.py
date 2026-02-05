from typing import TypedDict, Annotated, List, Optional, Union
from langchain_core.messages import BaseMessage
import operator

class FinancialAgentState(TypedDict):
    """
    Estado do Agente de Suporte Financeiro.
    Mantém o contexto através dos estágios da arquitetura.
    """
    # Histórico de mensagens da conversa
    messages: Annotated[List[BaseMessage], operator.add]
    
    # Input inicial do usuário
    user_input: str
    
    # Estágio 1: Classificação (Porteiro)
    intent: Optional[str]  # "investimento", "analise_documento", "transacao", etc.
    priority: Optional[str] # "alta", "baixa"
    
    # Estágio 2: Planejamento (Cérebro)
    plan_steps: Optional[List[str]]
    required_capabilities: Optional[List[str]] # ["data_analysis", "tool_use"]
    
    # Estágio 3: Execução (Mãos)
    # Resultados da análise intensiva (Gemini 3 Pro)
    analysis_report: Optional[str]
    # Resultados de ações/transações (Claude Opus)
    transaction_result: Optional[str]
    
    # Estágio 4: Verificação (Auditor)
    is_compliant: Optional[bool]
    compliance_notes: Optional[str]
    
    # Resposta final gerada
    final_response: Optional[str]

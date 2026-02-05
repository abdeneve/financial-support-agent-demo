from langgraph.graph import StateGraph, END
from .state import FinancialAgentState
from .nodes import (
    porter_node,
    planner_node,
    analyzer_node,
    action_node,
    auditor_node
)

def route_execution(state: FinancialAgentState):
    """
    Decide qual caminho de execução tomar baseado nas capacidades detectadas.
    """
    capabilities = state.get("required_capabilities", [])
    
    # Lógica simplificada de prioridade
    if "data_analysis" in capabilities and "tool_use" in capabilities:
        return "both" # Sequential: analyze then act
    elif "data_analysis" in capabilities:
        return "analyzer"
    elif "tool_use" in capabilities:
        return "action"
    else:
        return "skip"

def create_graph():
    workflow = StateGraph(FinancialAgentState)
    
    # Adicionar os nós
    workflow.add_node("porter", porter_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("analyzer", analyzer_node)
    workflow.add_node("action", action_node)
    workflow.add_node("auditor", auditor_node)
    
    # Definir o ponto de entrada
    workflow.set_entry_point("porter")
    
    # Arestas
    workflow.add_edge("porter", "planner")
    
    # Arestas condicionais do planejador
    def execution_router(state):
        caps = state.get("required_capabilities", [])
        if "data_analysis" in caps:
            return "analyzer"
        elif "tool_use" in caps:
            return "action"
        return "auditor"

    # Nota: LangGraph permite fan-out (paralelo) mas para simplificar vamos fazer roteamento condicional
    # Se precisar de ambos, o ideal seria nós paralelos, mas aqui faremos:
    # Se precisar analisar, vai pro analyzer. Se O Analyzer terminar e precisar de ação, vai pra action.
    # Vamos ajustar a lógica do grafo para ser mais robusta.
    
    # Versão robusta:
    workflow.add_conditional_edges(
        "planner",
        execution_router,
        {
            "analyzer": "analyzer",
            "action": "action",
            "auditor": "auditor"
        }
    )
    
    # Do Analyzer, podemos ir para Action (se necessário) ou direto para Auditor
    def post_analysis_router(state):
        caps = state.get("required_capabilities", [])
        if "tool_use" in caps:
            return "action"
        return "auditor"
        
    workflow.add_conditional_edges(
        "analyzer",
        post_analysis_router,
        {
            "action": "action",
            "auditor": "auditor"
        }
    )
    
    # Action sempre vai para auditor
    workflow.add_edge("action", "auditor")
    
    # Auditor finaliza
    workflow.add_edge("auditor", END)
    
    return workflow.compile()

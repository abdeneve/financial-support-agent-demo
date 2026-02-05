import os
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from .state import FinancialAgentState

# Função utilitária para obter LLM ou mock se sem chave
def get_llm(model_type: str, model_name: str, temperature: float = 0):
    """
    Retorna a instância do modelo apropriado ou um mock se as chaves não estiverem configuradas.
    Isso permite que a estrutura funcione mesmo sem API keys no ambiente de demo.
    """
    try:
        if model_type == "google":
            if os.getenv("GOOGLE_API_KEY"):
                return ChatGoogleGenerativeAI(model=model_name, temperature=temperature)
        elif model_type == "openai":
            if os.getenv("OPENAI_API_KEY"):
                # O-series models (o1, o3) typically do not support 'temperature'
                if model_name.startswith("o1") or model_name.startswith("o3"):
                     return ChatOpenAI(model=model_name)
                return ChatOpenAI(model=model_name, temperature=temperature)
        elif model_type == "anthropic":
            if os.getenv("ANTHROPIC_API_KEY"):
                return ChatAnthropic(model=model_name, temperature=temperature)
    except Exception as e:
        print(f"Erro ao inicializar {model_name}: {e}. Usando Mock.")
    
    # Mock/Fallback Class se não tiver chave (apenas para demonstração da arquitetura)
    class MockLLM:
        def invoke(self, messages):
            content = "Simulated response"
            last_msg = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
            
            if "CLASSIFY" in str(messages):
                content = "investimento"
            elif "PLAN" in str(messages):
                content = "1. Analisar perfil\n2. Verificar saldo\n3. Sugerir ativos"
            elif "ANALYSE" in str(messages):
                content = "Análise do documento: O relatório indica crescimento de 5%."
            elif "ACTION" in str(messages):
                content = "Transação executada com sucesso via API."
            elif "AUDIT" in str(messages):
                content = "APROVADO. Nenhuma violação de compliance detectada."
            
            return type('obj', (object,), {'content': content})()

    return MockLLM()

# --- 1. O PORTEIRO (Gemini Flash) ---
def porter_node(state: FinancialAgentState):
    """
    Estágio 1: Classificação de Intenção usando Gemini Flash.
    """
    print("--- 1. O PORTEIRO (Gemini Flash) ---")
    user_input = state["user_input"]
    
    llm = get_llm("google", "gemini-2.5-flash")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Você é um classificador de intenções para um suporte financeiro. "
                   "Classifique a entrada do usuário em uma das categorias: 'investimento', 'analise_documento', 'transacao', 'outros'. "
                   "Responda APENAS com a categoria."),
        ("human", "{input}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({"input": user_input})
    intent = response.content.strip().lower()
    
    print(f"Intenção detectada: {intent}")
    return {"intent": intent}

# --- 2. O CÉREBRO (OpenAI o3-mini) ---
def planner_node(state: FinancialAgentState):
    """
    Estágio 2: Criação de Plano de Ação usando OpenAI o3-mini.
    """
    print("--- 2. O CÉREBRO (OpenAI o3-mini) ---")
    intent = state["intent"]
    user_input = state["user_input"]
    
    llm = get_llm("openai", "o3-mini") # Usando o3-mini conforme doc
    
    system_prompt = (
        "Você é o cérebro de um assistente financeiro. Seu objetivo é criar um plano passo-a-passo. "
        "Baseado na intenção e no pedido, liste os passos necessários.\n"
        "Se precisar analisar dados complexos, inclua 'ANALYZE_DATA' nos passos.\n"
        "Se precisar executar ações bancárias, inclua 'EXECUTE_TRANSACTION' nos passos."
    )
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Intenção: {intent}\nPedido: {user_input}")
    ]
    
    response = llm.invoke(messages)
    plan_text = response.content
    
    # Lógica simples de extração de capacidades necessárias baseada no texto do plano
    capabilities = []
    if "ANALYZE_DATA" in plan_text or intent == "analise_documento":
        capabilities.append("data_analysis")
    if "EXECUTE_TRANSACTION" in plan_text or intent == "transacao":
        capabilities.append("tool_use")
        
    print(f"Plano gerado: {plan_text}")
    print(f"Capacidades necessárias: {capabilities}")
    
    return {
        "plan_steps": plan_text.split('\n'),
        "required_capabilities": capabilities
    }

# --- 3. A EXECUÇÃO (AS MÃOS) ---

def analyzer_node(state: FinancialAgentState):
    """
    Sub-estágio 3a: Análise Intensiva (Gemini 3 Pro - simulado/placeholder).
    """
    print("--- 3a. ANÁLISE DE DADOS (Gemini 3 Pro) ---")
    # Gemini 3 Pro (Ainda não disponível publicamente de forma ampla como 'gemini-3-pro' na lib, 
    # mas usando 'gemini-2.5-flash' para esta demo
    llm = get_llm("google", "gemini-2.5-flash") 
    
    user_input = state["user_input"]
    messages = [
        SystemMessage(content="Você é um analista financeiro especialista capaz de ler relatórios gigantescos."),
        HumanMessage(content=f"Analise os dados relevantes para este pedido: {user_input} (Simulação de leitura de PDF)")
    ]
    
    response = llm.invoke(messages)
    print("Análise concluída.")
    return {"analysis_report": response.content}

def action_node(state: FinancialAgentState):
    """
    Sub-estágio 3b: Ação e Tools (Claude).
    """
    print("--- 3b. AÇÃO E TOOLS (Claude) ---")
    llm = get_llm("anthropic", "claude-haiku-4-5")
    
    plan = state["plan_steps"]
    messages = [
        SystemMessage(content="Você é um agente executor seguro. Execute as ações descritas no plano."),
        HumanMessage(content=f"Execute as ações baseadas neste plano: {plan}")
    ]
    
    response = llm.invoke(messages)
    print("Ação executada.")
    return {"transaction_result": response.content}

# --- 4. O AUDITOR (Modelo Menor) ---
def auditor_node(state: FinancialAgentState):
    """
    Estágio 4: Verificação de Compliance (Modelo Menor/Rápido).
    """
    print("--- 4. O AUDITOR (Compliance check) ---")
    llm = get_llm("openai", "gpt-4o-mini") # Modelo menor/eficiente
    
    analysis = state.get("analysis_report", "N/A")
    transaction = state.get("transaction_result", "N/A")
    plan = state.get("plan_steps", [])
    
    prompt = (
        f"Analise se as ações propostas violam alguma regra de segurança.\n"
        f"Plano: {plan}\n"
        f"Análise gerada: {analysis}\n"
        f"Transação proposta: {transaction}\n"
        f"Responda apenas com 'APROVADO' ou 'REPROVADO' seguido de uma breve justificativa."
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content
    
    is_compliant = "APROVADO" in content.upper()
    
    print(f"Compliance status: {content}")
    
    final_output = f"Resposta do Agente:\n\nResultado da Auditoria: {content}\n\nDetalhes:\n{analysis}\n{transaction}"
    
    return {
        "is_compliant": is_compliant, 
        "compliance_notes": content,
        "final_response": final_output
    }

import os
import sys
from dotenv import load_dotenv

# Adicionar src ao path para importação correta
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from financial_agent.graph import create_graph

def main():
    load_dotenv()
    
    # Verificar chaves (apenas informativo)
    missing_keys = []
    if not os.getenv("GOOGLE_API_KEY"): missing_keys.append("GOOGLE_API_KEY")
    if not os.getenv("OPENAI_API_KEY"): missing_keys.append("OPENAI_API_KEY")
    if not os.getenv("ANTHROPIC_API_KEY"): missing_keys.append("ANTHROPIC_API_KEY")
    
    if missing_keys:
        print(f"AVISO: Chaves ausentes: {', '.join(missing_keys)}.")
        print("O agente rodará em modo MOCK (Simulação) para os modelos faltantes.\n")
    
    print("### Agente de Suporte Financeiro (LangGraph) ###")
    print("Digite sua solicitação (ex: 'Quero investir em ações' ou 'Analise este relatório')")
    
    graph = create_graph()
    
    while True:
        try:
            user_input = input("\nVocê: ")
            if user_input.lower() in ["sair", "exit", "quit"]:
                break
            
            print("\nProcessando...\n")
            
            initial_state = {"user_input": user_input, "messages": []}
            
            # Invocar o grafo
            result = graph.invoke(initial_state)
            
            print("\n--- RESPOSTA FINAL ---")
            print(result.get("final_response"))
            print("----------------------")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Erro durante execução: {e}")

if __name__ == "__main__":
    main()

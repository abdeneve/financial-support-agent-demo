# Agente de Suporte Financeiro

Este projeto implementa um agente de suporte financeiro utilizando **LangGraph**, **LangChain** e uma arquitetura multi-modelos (Gemini, OpenAI, Claude), conforme especificado em `docs/financial_agent_architecture.md`.

## Arquitetura

O sistema segue um fluxo de 4 estágios:

1.  **O Porteiro (Gemini Flash)**: Classifica a intenção do usuário.
2.  **O Cérebro (OpenAI o3-mini)**: Cria um plano de ação detalhado.
3.  **A Execução (Mãos)**:
    *   **Análise (Gemini 3 Pro)**: Leitura de documentos complexos.
    *   **Ação (Claude Opus)**: Execução de transações e uso de ferramentas.
4.  **O Auditor (Modelo Menor)**: Verificação de compliance e segurança.

## Pré-requisitos

*   Python 3.12+
*   Gerenciador de pacotes `uv` (recomendado) ou `pip`.

## Instalação

1.  Instale as dependências:
    ```bash
    uv sync
    # ou pip install -r requirements.txt (se exportado)
    ```

2.  Configure as variáveis de ambiente (opcional para demonstração):
    Crie um arquivo `.env` na raiz:
    ```env
    GOOGLE_API_KEY=seu_key
    OPENAI_API_KEY=seu_key
    ANTHROPIC_API_KEY=seu_key
    ```
    *Nota: Se as chaves não forem fornecidas, o agente rodará em modo MOCK (simulação).*

## Execução

Para iniciar o agente interativo via CLI:

```bash
uv run main.py
# ou
python main.py
```

## Estrutura do Código

*   `src/financial_agent/state.py`: Definição do estado (TypedDict).
*   `src/financial_agent/nodes.py`: Implementação dos nós (modelos).
*   `src/financial_agent/graph.py`: Definição do grafo e fluxo.
*   `main.py`: Ponto de entrada.

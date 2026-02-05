# Arquitetura do Agente de Suporte Financeiro

Este documento descreve a arquitetura projetada para o Agente de Suporte Financeiro, demonstrando o uso do LangGraph e a orquestração de múltiplas IAs especializadas.

## Visão Geral do Fluxo

O sistema opera em 4 estágios principais, garantindo eficiência, profundidade de análise e segurança.

### 1. A Entrada (O Porteiro) - **Gemini Flash**

*   **Função:** Classificação de Intenção e Triagem Inicial.
*   **Papel:** Recebe a mensagem do usuário (ex: "Olá, quero investir") e determina rapidamente o que deve ser feito.
*   **Justificativa:** Modelo extremamente rápido e de baixo custo, ideal para lidar com o alto volume de requisições iniciais sem latência perceptível.

### 2. O Planejamento (O Cérebro) - **OpenAI o3-mini**

*   **Função:** Raciocínio Complexo e Criação de Plano de Ação.
*   **Papel:** Analisa a intenção classificada e estrutura os passos necessários.
    *   *Exemplo de Raciocínio:* "O usuário quer investir. Preciso primeiro solicitar o perfil de risco, depois verificar o saldo disponível e, por fim, sugerir ativos adequados."
*   **Justificativa:** Modelos "reasoning" (o-series) são superiores em quebrar problemas complexos em etapas lógicas e estruturadas.

### 3. A Execução (As Mãos)

Esta etapa é dividida em agentes especializados conforme a natureza da tarefa:

#### Análise de Dados Intensiva - **Gemini 3 Pro**
*   **Função:** Leitura e Análise de Grandes Volumes de Dados.
*   **Papel:** Processar relatórios financeiros extensos (ex: PDFs de 500 páginas), extrair insights e resumir informações.
*   **Justificativa:** Janela de contexto massiva (2M tokens) permite a ingestão completa de documentos longos sem perda de informação.

#### Ação e Uso de Ferramentas - **Claude Opus**
*   **Função:** Execução de Transações e Integração com Sistemas.
*   **Papel:** Interagir com APIs bancárias, executar ordens de compra/venda e garantir a formatação correta dos payloads.
*   **Justificativa:** Reconhecido por sua alta confiabilidade em "Tool Use" e aderência a instruções de segurança, crucial para operações financeiras reais.

### 4. A Verificação (O Auditor) - **Modelo Menor / Especializado**

*   **Função:** Compliance e Verificação de Segurança (Guardrails).
*   **Papel:** Analisa a resposta final ou a ação proposta antes que ela chegue ao usuário ou sistema bancário. Garante que nenhuma regra regulatória ou política de segurança foi violada.
*   **Justificativa:** Uma camada final de segurança desacoplada garante que "alucinações" das etapas anteriores sejam barradas. Modelos menores são eficientes para tarefas de classificação binária (Aprovado/Reprovado).

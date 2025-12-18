# Auditoria de Hipertensão com IA Híbrida

Este projeto é uma ferramenta de **Engenharia de Dados e IA** projetada para varrer bancos de dados médicos e identificar pacientes com **Hipertensão Arterial (HAS)** baseando-se em textos não estruturados (evolução médica, anamnese).

## 🚀 Como Funciona (Arquitetura Híbrida)

O sistema utiliza uma abordagem de "Funil de Inteligência" para equilibrar custo e precisão:

1.  **Ingestão Maleável:** Conecta em qualquer tabela PostgreSQL definida no `config/settings.yaml`.
2.  **Filtro Fuzzy (Local):** Usa algoritmos de similaridade (`RapidFuzz`) para encontrar termos médicos (ex: "hipertensao", "losartana"), tolerando erros de digitação (ex: "hipertnsao") sem gastar créditos de IA.
3.  **Análise Semântica (LLM):** Se o filtro encontrar um termo, o texto é enviado para o **Google Gemini** (via LangChain). A IA verifica o contexto para evitar falsos positivos comuns, como:
    *   *"Paciente nega hipertensão"* (O filtro pegaria, a IA descarta).
    *   *"Mãe com histórico de HAS"* (O filtro pegaria, a IA descarta).

## ⚙️ Configuração

1.  **Termos Médicos:** Edite `config/termos.json` para adicionar novas variações de doenças ou medicamentos.
2.  **Banco de Dados:** Edite `config/settings.yaml` para apontar para sua tabela/coluna alvo.
3.  **Credenciais:** Crie um arquivo `.env` na raiz com as credenciais do banco e a API Key do Google.

## 🛠️ Instalação e Execução

1.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    python -m spacy download pt_core_news_sm
    ```

2.  Execute o auditor:
    ```bash
    python main.py
    ```

## 📊 Output
O sistema imprime no console um relatório dos IDs confirmados e a justificativa gerada pela IA.
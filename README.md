# Streamlit + Google Sheets (App de Análise de Ações)

Este app lê uma planilha do Google Sheets (aba **ativos**) e exibe:
- Tabela da carteira
- Filtros por tag e busca de ticker
- Gráfico de preços (últimos 6 meses) via `yfinance`
- Cálculos simples: preço atual, valor investido, P/L (didático)

## Como rodar localmente
1. Crie um **Projeto no Google Cloud** e gere uma **Service Account** com papel "Editor" (ou apenas acesso à planilha).
2. Crie uma credencial JSON e **compartilhe sua planilha** com o e-mail da service account (permissão de leitura).
3. Anote o **ID da planilha** (está na URL entre `/d/` e `/edit`).
4. Salve o JSON da service account e o ID da planilha nos segredos do Streamlit ou como variáveis locais.

### Opção A — Rodar no Streamlit Cloud (recomendado e grátis)
- Suba este repositório para o GitHub.
- No Streamlit Community Cloud, crie um app apontando para `app.py`.
- Em **Secrets**, adicione:
  ```toml
  SHEET_ID = "SEU_ID_DA_PLANILHA"
  [gcp_service_account]
  type = "service_account"
  project_id = "seu-projeto"
  private_key_id = "xxxx"
  private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
  client_email = "service-account@seu-projeto.iam.gserviceaccount.com"
  client_id = "1234567890"
  token_uri = "https://oauth2.googleapis.com/token"

  ```
- Compartilhe a planilha com o **client_email** acima (leitura).

### Opção B — Rodar local
- Instale dependências:
  ```bash
  pip install -r requirements.txt
  ```
- Crie um arquivo `.streamlit/secrets.toml` (mesmo conteúdo acima).
- Rode:
  ```bash
  streamlit run app.py
  ```

## Estrutura da planilha (aba 'ativos')
Use o arquivo `sample_sheet.csv` como referência para criar sua planilha no Google Sheets (mantenha os cabeçalhos).

## Observações
- `yfinance` não é fonte oficial, use para fins educacionais.
- Ajuste o cálculo de P/L conforme seus dados reais (lucro por ação, etc.).
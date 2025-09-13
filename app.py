import streamlit as st
import pandas as pd
import yfinance as yf
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

st.set_page_config(page_title="Análise de Ações — Google Sheets", layout="wide")

st.title("📊 Análise de Ações — Google Sheets (grátis)")
st.caption("Lendo carteira de uma planilha do Google Sheets e exibindo métricas e gráficos — uso educacional.")

# ====== Autenticação Google ======
# Secrets devem conter:
# SHEET_ID = "ID da planilha"
# [gcp_service_account] ... JSON da Service Account
try:
    scopes = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
    creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    gc = gspread.authorize(creds)

    SHEET_ID = st.secrets.get("SHEET_ID", "")
    if not SHEET_ID:
        st.error("⚠️ Defina SHEET_ID nos secrets do Streamlit.")
        st.stop()

    sh = gc.open_by_key(SHEET_ID)
    ws = sh.worksheet("ativos")
    df = pd.DataFrame(ws.get_all_records())
except Exception as e:
    st.error(f"Erro ao conectar na planilha: {e}")
    st.info("Dica: compartilhe a planilha com o e-mail da Service Account e garanta que o SHEET_ID está correto.")
    st.stop()

if df.empty:
    st.warning("A aba 'ativos' está vazia. Crie cabeçalhos e linhas (veja sample_sheet.csv).")
    st.stop()

# Normalização básica
expected_cols = ["ticker","nome","preco_medio","quant","alvo","stop","tese","tag","lucro_12m","atualizacao"]
for c in expected_cols:
    if c not in df.columns:
        df[c] = None

# Conversões
num_cols = ["preco_medio","quant","alvo","stop","lucro_12m"]
for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# ====== Sidebar filtros ======
with st.sidebar:
    st.header("Filtros")
    tags = ["(todas)"] + sorted([t for t in df["tag"].dropna().unique()])
    tag_sel = st.selectbox("Tag", tags, index=0)

    search = st.text_input("Buscar ticker ou nome", "")
    st.markdown("---")
    st.write("Fonte de preços: yfinance (não-oficial)")
    st.write("Dica: use tickers com sufixo .SA para ações brasileiras (ex.: PETR4.SA)")

base = df.copy()
if tag_sel != "(todas)":
    base = base[base["tag"] == tag_sel]
if search:
    s = search.lower()
    base = base[base["ticker"].str.lower().str.contains(s) | base["nome"].str.lower().str.contains(s)]

st.subheader("📋 Carteira")
st.dataframe(base, use_container_width=True)

# ====== Baixar preços ======
tickers = list(set([t for t in base["ticker"].dropna().astype(str) if t]))
if not tickers:
    st.info("Nenhum ticker selecionado.")
    st.stop()

with st.spinner("Baixando preços (últimos 6 meses)..."):
    prices = yf.download(tickers=" ".join(tickers), period="6mo", interval="1d", group_by="ticker", auto_adjust=True, progress=False)
st.success("Cotações carregadas.")

# Preço atual (último fechamento)
latest_prices = {}
if isinstance(prices.columns, pd.MultiIndex):
    # múltiplos tickers
    for t in tickers:
        try:
            latest_prices[t] = prices[t]["Close"].dropna().iloc[-1]
        except Exception:
            latest_prices[t] = None
else:
    # único ticker
    latest_prices[tickers[0]] = prices["Close"].dropna().iloc[-1]

base["preco_atual"] = base["ticker"].map(latest_prices)
base["valor_investido"] = (base["preco_medio"] * base["quant"]).round(2)
base["valor_atual"] = (base["preco_atual"] * base["quant"]).round(2)
base["resultado"] = (base["valor_atual"] - base["valor_investido"]).round(2)

# P/L didático (preço atual / lucro por ação)
base["lucro_por_acao"] = (base["lucro_12m"] / base["quant"]).where(base["quant"] > 0)
base["PL_simplificado"] = (base["preco_atual"] / base["lucro_por_acao"]).round(2)

# ====== Métricas rápidas ======
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Investido", f"{base['valor_investido'].sum():,.2f}")
col2.metric("Valor Atual", f"{base['valor_atual'].sum():,.2f}")
col3.metric("Resultado", f"{base['resultado'].sum():,.2f}")
col4.metric("Qtde Tickers", f"{len(tickers)}")

# ====== Gráfico ======
st.subheader("📈 Série de Preços (Close) — últimos 6 meses")
if isinstance(prices.columns, pd.MultiIndex):
    closes = pd.DataFrame({ t: prices[t]["Close"] for t in tickers if t in prices.columns.get_level_values(0) })
else:
    closes = prices[["Close"]].rename(columns={"Close": tickers[0]})
st.line_chart(closes)

# ====== Tabela de resultados ======
st.subheader("🔎 Detalhes por ativo")
st.dataframe(base[["ticker","nome","preco_medio","preco_atual","quant","valor_investido","valor_atual","resultado","alvo","stop","PL_simplificado","tese","tag","atualizacao"]], use_container_width=True)

st.info("Aviso: indicadores e P/L são exemplos didáticos. Ajuste para seus dados reais (EPS, lucro por ação, etc.).")
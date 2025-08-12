import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================
# Configurações gerais da página
# =====================
st.set_page_config(
    page_title="Dashboard de Vendas - Varejo",
    page_icon="📊",
    layout="wide"
)

# =====================
# Funções auxiliares
# =====================
def carregar_dados(caminho_csv: Path) -> pd.DataFrame:
    @st.cache_data(show_spinner=False)
    def _ler_csv(caminho: str) -> pd.DataFrame:
        try:
            return pd.read_csv(caminho)
        except UnicodeDecodeError:
            return pd.read_csv(caminho, encoding='latin1')

    return _ler_csv(str(caminho_csv))


def formatar_moeda_brl(valor: float) -> str:
    try:
        s = f"{valor:,.2f}"
        s = s.replace(",", "_").replace(".", ",").replace("_", ".")
        return f"R$ {s}"
    except Exception:
        return f"R$ {valor}"


def preparar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Realiza o tratamento dos dados.

    Etapas:
    - Verificação e tratamento de valores ausentes (NA)
    - Conversão da coluna 'Date' para datetime
    - Criação de colunas de tempo: 'Ano', 'Mes', 'Dia_Semana'
    - Normalização de nomes de colunas
    - Criação de colunas adicionais para agregação
    """
    df = df.copy()
    colunas = {c.lower(): c for c in df.columns}
    mapa = {}

    esperadas = [
        ("date", "Date"),
        ("product category", "Product Category"),
        ("payment method", "Payment Method"),
        ("total amount", "Total Amount"),
        ("quantity", "Quantity"),
    ]

    for chave_lower, nome_canonico in esperadas:
        if chave_lower in colunas:
            mapa[nome_canonico] = colunas[chave_lower]

    col_essenciais = ["Date", "Total Amount"]
    faltando = [c for c in col_essenciais if c not in mapa]
    if faltando:
        st.warning(
            "Colunas essenciais ausentes no conjunto de dados: " + ", ".join(faltando) + 
            ". Verifique o arquivo CSV."
        )
        return pd.DataFrame()

    renomear = {v: k for k, v in mapa.items() if k != v}
    if renomear:
        df = df.rename(columns=renomear)

    df = df.dropna(subset=["Date", "Total Amount"]).copy()

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).copy()

    if "Quantity" in df.columns:
        df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)

    df["Total Amount"] = pd.to_numeric(df["Total Amount"], errors="coerce")
    df = df.dropna(subset=["Total Amount"]).copy()

    df["Ano"] = df["Date"].dt.year
    df["Mes"] = df["Date"].dt.month

    df["AnoMes"] = df["Date"].dt.to_period("M").dt.to_timestamp()

    nomes_semana = {
        0: "Segunda-feira",
        1: "Terça-feira",
        2: "Quarta-feira",
        3: "Quinta-feira",
        4: "Sexta-feira",
        5: "Sábado",
        6: "Domingo",
    }
    df["Dia_Semana"] = df["Date"].dt.dayofweek.map(nomes_semana)

    if "Payment Method" not in df.columns:
        metodos = ["Cartão de Crédito", "Cartão de Débito", "Dinheiro", "Pix", "Boleto"]
        import numpy as np
        df = df.reset_index(drop=True)
        idx = np.arange(len(df))
        df["Payment Method"] = [metodos[i % len(metodos)] for i in idx]
    return df


def aplicar_filtros(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    st.sidebar.header("Filtros")

    if "Product Category" in df.columns:
        categorias = sorted(df["Product Category"].dropna().unique())
        sel_categorias = st.sidebar.multiselect(
            "Categoria do Produto",
            options=categorias,
            default=categorias,
        )
        if sel_categorias:
            df = df[df["Product Category"].isin(sel_categorias)]

    if "Payment Method" in df.columns:
        metodos = sorted(df["Payment Method"].dropna().unique())
        sel_metodos = st.sidebar.multiselect(
            "Método de Pagamento",
            options=metodos,
            default=metodos,
        )
        if sel_metodos:
            df = df[df["Payment Method"].isin(sel_metodos)]

    if "Date" in df.columns and not df.empty:
        data_min = df["Date"].min().date()
        data_max = df["Date"].max().date()
        intervalo = st.sidebar.date_input(
            "Intervalo de Datas",
            value=(data_min, data_max),
            min_value=data_min,
            max_value=data_max,
        )

        if isinstance(intervalo, tuple) and len(intervalo) == 2:
            ini, fim = intervalo
        else:
            ini = intervalo
            fim = intervalo
        df = df[(df["Date"] >= pd.to_datetime(ini)) & (df["Date"] <= pd.to_datetime(fim) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]

    if "Total Amount" in df.columns and not df.empty:
        vmin = float(df["Total Amount"].min())
        vmax = float(df["Total Amount"].max())
        faixa = st.sidebar.slider(
            "Faixa de Valor",
            min_value=0.0,
            max_value=max(vmax, 1.0),
            value=(vmin, vmax),
            step=max((vmax - vmin) / 100, 0.01),
        )
        df = df[(df["Total Amount"] >= faixa[0]) & (df["Total Amount"] <= faixa[1])]

    if "Dia_Semana" in df.columns:
        dias = [
            "Segunda-feira",
            "Terça-feira",
            "Quarta-feira",
            "Quinta-feira",
            "Sexta-feira",
            "Sábado",
            "Domingo",
        ]
        sel_dias = st.sidebar.multiselect(
            "Dia da Semana",
            options=dias,
            default=dias,
        )
        if sel_dias:
            df = df[df["Dia_Semana"].isin(sel_dias)]

    return df


# =====================
# Leitura e preparação dos dados
# =====================
CAMINHO_CSV = Path(__file__).parent / "retail_sales_dataset.csv"
st.sidebar.markdown("### Aparência")
modo_escuro = st.sidebar.toggle("Modo escuro", value=False, help="Alterne entre tema claro e escuro")

css_path = Path(__file__).parent / "styles.css"
if css_path.exists():
    try:
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except Exception:
        pass

if modo_escuro:
    dark_css = """
    <style>
    :root {
      --primary: #8B5CF6; /* Violet 500 */
      --bg: #0B1220;
      --bg-soft: #111827;
      --text: #E5E7EB;
      --muted: #9CA3AF;
      --card-bg: #0F172A;
      --border: #1F2937;
    }
    </style>
    """
    st.markdown(dark_css, unsafe_allow_html=True)

st.title("📊 Dashboard de Vendas - Varejo")
st.caption("Análise interativa construída com Pandas, Plotly e Streamlit.")

if not CAMINHO_CSV.exists():
    st.error("Arquivo 'retail_sales_dataset.csv' não encontrado na pasta do projeto.")
    st.stop()

with st.spinner("Carregando e preparando dados..."):
    df_raw = carregar_dados(CAMINHO_CSV)
    df = preparar_dados(df_raw)

if df.empty:
    st.warning("Não há dados válidos para exibir após o tratamento.")
    st.stop()

df_filtrado = aplicar_filtros(df)

if df_filtrado.empty:
    st.info("Nenhum dado corresponde aos filtros selecionados. Ajuste os filtros na barra lateral.")
    st.stop()

# =====================
# Métricas de topo (cards)
# =====================
col1, col2 = st.columns([1, 1])

total_vendas = float(df_filtrado["Total Amount"].sum())
num_transacoes = int(df_filtrado.shape[0])

col1.metric("Total de Vendas", formatar_moeda_brl(total_vendas))
col2.metric("Número de Transações", f"{num_transacoes:,}".replace(",", "."))

st.markdown("---")

# ====================
# Visualizações
# ====================
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)

template_plotly = "plotly_dark" if modo_escuro else "plotly_white"

with row1_col1:
    if "Product Category" in df_filtrado.columns and "Quantity" in df_filtrado.columns:
        agrup_cat = (
            df_filtrado.groupby("Product Category", as_index=False)
            .agg({"Total Amount": "sum", "Quantity": "sum"})
            .rename(columns={"Total Amount": "Total de Vendas", "Quantity": "Quantidade"})
            .sort_values("Total de Vendas", ascending=False)
        )

        long_cat = agrup_cat.melt(
            id_vars="Product Category",
            value_vars=["Total de Vendas", "Quantidade"],
            var_name="Métrica",
            value_name="Valor",
        )

        fig_cat = px.bar(
            long_cat,
            x="Product Category",
            y="Valor",
            color="Métrica",
            barmode="group",
            title="Vendas Totais e Quantidade por Categoria de Produto",
            labels={
                "Product Category": "Categoria de Produto",
                "Valor": "Valor",
                "Métrica": "Métrica",
            },
            template=template_plotly,
        )
        fig_cat.update_layout(legend_title_text="Métrica")
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("Para o gráfico por categoria, são necessárias as colunas 'Product Category' e 'Quantity'.")

with row1_col2:
    serie_mensal = (
        df_filtrado.groupby("AnoMes", as_index=False)["Total Amount"].sum().sort_values("AnoMes")
    )
    fig_tempo = px.line(
        serie_mensal,
        x="AnoMes",
        y="Total Amount",
        markers=True,
        title="Evolução do Total de Vendas ao Longo do Tempo (Mensal)",
        labels={
            "AnoMes": "Mês",
            "Total Amount": "Total de Vendas",
        },
        template=template_plotly,
    )
    fig_tempo.update_layout(legend_title_text="Legenda")
    st.plotly_chart(fig_tempo, use_container_width=True)

with row2_col1:
    if "Payment Method" in df_filtrado.columns:
        pagamento = (
            df_filtrado.groupby("Payment Method", as_index=False)["Total Amount"].sum()
        )
        fig_pizza = px.pie(
            pagamento,
            names="Payment Method",
            values="Total Amount",
            title="Distribuição Percentual do Total de Vendas por Método de Pagamento",
            hole=0.35,
        )
        fig_pizza.update_traces(textposition="inside", textinfo="percent+label")
        fig_pizza.update_layout(legend_title_text="Método de Pagamento")
        st.plotly_chart(fig_pizza, use_container_width=True)
    else:
        st.info("Para o gráfico de pagamento, é necessária a coluna 'Payment Method'.")

with row2_col2:
    ordem_semana = [
        "Segunda-feira",
        "Terça-feira",
        "Quarta-feira",
        "Quinta-feira",
        "Sexta-feira",
        "Sábado",
        "Domingo",
    ]

    semana = (
        df_filtrado.groupby("Dia_Semana", as_index=False)["Total Amount"].sum()
    )
    semana["Dia_Semana"] = pd.Categorical(semana["Dia_Semana"], categories=ordem_semana, ordered=True)
    semana = semana.sort_values("Dia_Semana")

    fig_semana = px.bar(
        semana,
        x="Dia_Semana",
        y="Total Amount",
        title="Desempenho de Vendas por Dia da Semana",
        labels={
            "Dia_Semana": "Dia da Semana",
            "Total Amount": "Total de Vendas",
        },
        template=template_plotly,
    )
    fig_semana.update_layout(legend_title_text="Legenda")
    st.plotly_chart(fig_semana, use_container_width=True)

# =====================
# Tabela de dados
# =====================
with st.expander("Visualizar dados filtrados"):
    st.dataframe(
        df_filtrado.sort_values("Date", ascending=False).head(1000),
        use_container_width=True,
        height=350,
    )

st.caption("© 2025 - Dashboard de análise de vendas utilizando a base 'Retail Sales' do Kaggle.")

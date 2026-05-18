import sys
from pathlib import Path

APP_DIR = Path(__file__).parent
sys.path.insert(0, str(APP_DIR))

import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from PIL import Image

# ── Configuração da página ────────────────────────────────
_icon = Image.open(APP_DIR / "static" / "icon_chuva.png")
st.set_page_config(
    page_title="Chuvas de Campina Grande",
    page_icon=_icon,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state: dark mode ──────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# ── Carrega CSS e HTML externos ───────────────────────────
from utils.loader import carregar_css, carregar_componentes

st.markdown(carregar_css(dark=st.session_state.dark_mode), unsafe_allow_html=True)
html = carregar_componentes()

# (dark mode carregado via carregar_css)

# ── Fix: renomeia ícones + ajusta caption + cor da aba ───
st.markdown("""
<style>
/* 1. Caption maior */
[data-testid="stCaptionContainer"] p {
    font-size: 0.96em !important;
    color: #5B7A99 !important;
    font-style: italic;
}

/* 2. Aba selecionada só azul */
[data-baseweb="tab"][aria-selected="true"] {
    border-bottom: 3px solid #5B9BD5 !important;
    color: #2C5F8A !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    border-bottom: 3px solid #5B9BD5 !important;
    color: #2C5F8A !important;
}
[data-baseweb="tab-highlight"] {
    background-color: #5B9BD5 !important;
}

/* 3. Ícones Material: estilo base para permitir substituição */
span.material-symbols-rounded {
    font-family: inherit !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #5B9BD5 !important;
    letter-spacing: normal !important;
    vertical-align: middle !important;
    overflow: hidden !important;
    white-space: nowrap !important;
    width: auto !important;
}
</style>

<script>
const fixIcons = () => {
    document.querySelectorAll('span.material-symbols-rounded').forEach(el => {
        const txt = el.textContent.trim();
        if (txt.includes('arrow_right') || txt === 'arrow_right') {
            el.textContent = '▶ Expandir';
            el.style.fontSize = '12px';
            el.style.color = '#5B9BD5';
            el.style.fontFamily = 'Lora, Georgia, serif';
        } else if (txt.includes('arrow_drop_down') || txt.includes('expand_more')) {
            el.textContent = '▼ Recolher';
            el.style.fontSize = '12px';
            el.style.color = '#5B9BD5';
            el.style.fontFamily = 'Lora, Georgia, serif';
        } else if (txt.includes('keyboard_double') || txt.includes('chevron')) {
            el.textContent = '';
            el.style.fontSize = '0';
        }
    });
};
document.addEventListener('DOMContentLoaded', fixIcons);
setTimeout(fixIcons, 300);
setTimeout(fixIcons, 800);
setTimeout(fixIcons, 2000);
</script>
""", unsafe_allow_html=True)

# ── JS via components.html: acessa window.parent (DOM real) ──
components.html("""
<script>
const fix = () => {
    try {
        const doc = window.parent.document;
        doc.querySelectorAll('span.material-symbols-rounded, span.material-icons').forEach(el => {
            const txt = el.textContent.trim();
            if (txt.includes('arrow_right') || txt === 'chevron_right') {
                el.textContent = '▶ Expandir tabela';
                el.style.cssText += 'font-size:13px!important;color:#5B9BD5!important;font-family:Georgia,serif!important;';
            } else if (txt.includes('arrow_drop_down') || txt.includes('expand_more') || txt.includes('arrow_down') || txt === 'arrow_drop_down') {
                el.textContent = '▼ Recolher tabela';
                el.style.cssText += 'font-size:13px!important;color:#2C5F8A!important;font-family:Georgia,serif!important;';
            } else if (txt.includes('keyboard_double') || txt.includes('keyboard_arrow')) {
                el.style.cssText += 'font-size:0!important;color:transparent!important;overflow:hidden!important;';
            }
        });
    } catch(e) {}
};
// MutationObserver: re-aplica sempre que o React re-renderiza
try {
    const observer = new MutationObserver(fix);
    observer.observe(window.parent.document.body, { childList: true, subtree: true });
} catch(e) {}
fix();
setTimeout(fix, 500);
setTimeout(fix, 1500);
</script>
""", height=0)

# ── Imports do projeto ────────────────────────────────────
from src.carregamento import buscar_dados_chuva
from src.limpeza import limpar_dados, agregar_mensal, agregar_anual, agregar_junho
from src.graficos import (
    grafico_mensal_por_ano,
    grafico_total_anual,
    grafico_heatmap,
    grafico_junho,
    grafico_boxplot,
)

# ═════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(html["sidebar"], unsafe_allow_html=True)

    # Botão Dark/Light Mode
    modo  = "Modo Claro"  if st.session_state.dark_mode else "Modo Escuro"
    icone = "☀️"          if st.session_state.dark_mode else "🌙"
    if st.button(f"{icone}  {modo}", use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

    st.markdown(html["divisor"], unsafe_allow_html=True)

    ANO_ATUAL = datetime.now().year
    anos_range = st.slider(
        "Período de análise",
        min_value=2000,
        max_value=ANO_ATUAL - 1,
        value=(2015, ANO_ATUAL - 1),
    )

    st.markdown(html["divisor"], unsafe_allow_html=True)
    st.markdown("**Anos para comparar:**")

ANO_INI, ANO_FIM = anos_range

# ═════════════════════════════════════════════════════════
# DADOS
# ═════════════════════════════════════════════════════════
@st.cache_data(ttl=3600, show_spinner="Buscando dados de chuva...")
def carregar(ini: int, fim: int):
    df = buscar_dados_chuva(ini, fim)
    return limpar_dados(df)

df        = carregar(ANO_INI, ANO_FIM)
df_mensal = agregar_mensal(df)
df_anual  = agregar_anual(df)
df_junho  = agregar_junho(df)
anos_disponiveis = sorted(df["ano"].unique().tolist())

with st.sidebar:
    anos_sel = st.multiselect(
        "Selecione os anos",
        options=anos_disponiveis,
        default=anos_disponiveis[-4:] if len(anos_disponiveis) >= 4 else anos_disponiveis,
    )
    if not anos_sel:
        anos_sel = anos_disponiveis[-3:]

    st.markdown("""
    <hr style="border:none;border-top:1px solid #D0DCF0;margin:12px 0"/>
    <p style="font-family:'Lora',serif;color:#8899AA;font-size:0.78em;text-align:center;line-height:1.8;margin:0">
      Campina Grande — PB<br>Lat: -7.23° · Lon: -35.88°<br><br>
      Fonte: <em>Open-Meteo Archive API</em>
    </p>""", unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════
# HERO
# ═════════════════════════════════════════════════════════
st.markdown(html["hero"],    unsafe_allow_html=True)
st.markdown(html["divisor"], unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════
# KPIs
# ═════════════════════════════════════════════════════════
c1, c2, c3, c4, c5 = st.columns(5)
total_periodo = df["precipitacao_mm"].sum()
ano_chuvoso   = df_anual.loc[df_anual["total_chuva"].idxmax(), "ano"]
media_anual   = df_anual["total_chuva"].mean()
media_junho   = df_junho["chuva_junho"].mean()
maior_dia     = df["precipitacao_mm"].max()
data_maior    = df.loc[df["precipitacao_mm"].idxmax(), "data"].strftime("%d/%m/%Y")

c1.metric("Total no Período", f"{total_periodo:,.0f} mm")
c2.metric("Ano mais chuvoso", str(ano_chuvoso))
c3.metric("Média Anual",      f"{media_anual:,.0f} mm")
c4.metric("Média de Junho",   f"{media_junho:,.0f} mm")
c5.metric("Maior dia",        f"{maior_dia:.1f} mm", delta=data_maior)

st.markdown(html["divisor"], unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════
# ABAS COM GRÁFICOS
# ═════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Mensal por Ano", "Total Anual", "Mapa de Calor",
    "Junho / São João", "Distribuição",
])

with tab1:
    st.plotly_chart(grafico_mensal_por_ano(df_mensal, anos_sel), use_container_width=True)
    st.caption("Comparativo mensal entre os anos selecionados. Junho destacado — o mês do São João.")

with tab2:
    st.plotly_chart(grafico_total_anual(df_anual), use_container_width=True)
    st.caption("Evolução do volume total de chuvas por ano com linha de média histórica.")

with tab3:
    st.plotly_chart(grafico_heatmap(df_mensal), use_container_width=True)
    st.caption("Quanto mais intensa a cor, maior o volume de chuva naquele mês.")

with tab4:
    st.plotly_chart(grafico_junho(df_junho), use_container_width=True)
    st.markdown(html["saojao"], unsafe_allow_html=True)

with tab5:
    st.plotly_chart(grafico_boxplot(df), use_container_width=True)
    st.caption("Distribuição dos valores diários de chuva em cada mês ao longo dos anos.")

# ═════════════════════════════════════════════════════════
# TABELA
# ═════════════════════════════════════════════════════════
st.markdown(html["divisor"], unsafe_allow_html=True)

# Tabela com botão próprio — sem st.expander (evita bug do ícone Material)
if "show_table" not in st.session_state:
    st.session_state.show_table = False

label = "▼  Recolher tabela" if st.session_state.show_table else "▶  Expandir tabela"
if st.button(label, key="toggle_table"):
    st.session_state.show_table = not st.session_state.show_table
    st.rerun()

if st.session_state.show_table:
    st.dataframe(
        df_mensal.rename(columns={
            "ano": "Ano", "mes": "Mês", "mes_nome": "Nome do Mês",
            "total_chuva": "Total (mm)", "dias_com_chuva": "Dias c/ Chuva",
            "media_diaria": "Média Diária (mm)", "max_diario": "Máx Diário (mm)",
        }).style.background_gradient(subset=["Total (mm)"], cmap="YlOrRd"),
        use_container_width=True,
    )

# ═════════════════════════════════════════════════════════
# RODAPÉ
# ═════════════════════════════════════════════════════════
st.markdown(html["divisor"], unsafe_allow_html=True)
components.html(html["embaixo"], height=160)
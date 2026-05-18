import plotly.graph_objects as go
import pandas as pd

# ── Paleta São João Clean ─────────────────────────────────────────────────────
COR = {
    "fundo":     "#FAFBFF",
    "fundo2":    "#F0F4FF",
    "azul":      "#5B9BD5",
    "azul_bebe": "#89CFF0",
    "azul_esc":  "#2C5F8A",
    "vermelho":  "#C0392B",
    "amarelo":   "#E8A020",
    "verde":     "#27AE60",
    "laranja":   "#E67E22",
    "cinza":     "#8899AA",
    "texto":     "#1A2B3C",
    "borda":     "#D0DCF0",
}

CORES_SERIES = [
    "#C0392B", "#E8A020", "#27AE60",
    "#5B9BD5", "#8E44AD", "#E67E22",
    "#16A085", "#E91E63", "#2980B9", "#F39C12",
]

LAYOUT_BASE = dict(
    paper_bgcolor=COR["fundo"],
    plot_bgcolor=COR["fundo2"],
    font=dict(family="Georgia, 'Times New Roman', serif", color=COR["texto"], size=13),
    title_font=dict(family="Georgia, serif", size=17, color=COR["azul_esc"]),
    legend=dict(
        bgcolor="rgba(240,244,255,0.95)",
        bordercolor=COR["borda"],
        borderwidth=1,
        font=dict(color=COR["texto"]),
    ),
    margin=dict(t=65, b=50, l=60, r=30),
)

def _axes(fig, xlabel="", ylabel=""):
    style = dict(
        gridcolor=COR["borda"],
        linecolor=COR["borda"],
        tickfont=dict(color=COR["cinza"], size=11),
        title_font=dict(color=COR["azul_esc"], size=12),
        zeroline=False,
    )
    fig.update_xaxes(title_text=xlabel, **style)
    fig.update_yaxes(title_text=ylabel, **style)
    return fig


# ── 1. Barras mensais por ano ─────────────────────────────────────────────────
def grafico_mensal_por_ano(df_mensal: pd.DataFrame, anos_sel: list) -> go.Figure:
    MESES = ["Jan","Fev","Mar","Abr","Mai","Jun",
             "Jul","Ago","Set","Out","Nov","Dez"]
    fig = go.Figure()
    df_f = df_mensal[df_mensal["ano"].isin(anos_sel)]

    for i, ano in enumerate(sorted(anos_sel)):
        d = df_f[df_f["ano"] == ano].sort_values("mes")
        fig.add_trace(go.Bar(
            x=MESES, y=d["total_chuva"],
            name=str(ano),
            marker_color=CORES_SERIES[i % len(CORES_SERIES)],
            opacity=0.85,
            hovertemplate=f"<b>{ano}</b><br>%{{x}}: %{{y:.1f}} mm<extra></extra>",
        ))

    # Destaque junho — cor de bandeirinha sem emoji
    fig.add_vrect(
        x0=4.5, x1=5.5,
        fillcolor=COR["amarelo"], opacity=0.08, line_width=0,
        annotation_text="Junho", annotation_position="top",
        annotation_font_color=COR["amarelo"],
        annotation_font_size=11,
    )
    fig.update_layout(**LAYOUT_BASE, title="Precipitação Mensal por Ano", barmode="group", bargap=0.18)
    return _axes(fig, "Mês", "Precipitação (mm)")


# ── 2. Total anual ────────────────────────────────────────────────────────────
def grafico_total_anual(df_anual: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_anual["ano"], y=df_anual["total_chuva"],
        mode="lines+markers",
        name="Total anual",
        line=dict(color=COR["azul"], width=3),
        marker=dict(size=9, color=COR["vermelho"],
                    line=dict(color=COR["azul_esc"], width=2)),
        fill="tozeroy",
        fillcolor="rgba(91,155,213,0.10)",
        hovertemplate="<b>%{x}</b><br>Total: %{y:.0f} mm<extra></extra>",
    ))
    media = df_anual["total_chuva"].mean()
    fig.add_hline(y=media, line_dash="dot", line_color=COR["vermelho"], opacity=0.6,
                  annotation_text=f"Média {media:.0f} mm",
                  annotation_font_color=COR["vermelho"])
    fig.update_layout(**LAYOUT_BASE, title="Precipitação Total por Ano")
    return _axes(fig, "Ano", "Total (mm)")


# ── 3. Heatmap ────────────────────────────────────────────────────────────────
def grafico_heatmap(df_mensal: pd.DataFrame) -> go.Figure:
    MESES = ["Jan","Fev","Mar","Abr","Mai","Jun",
             "Jul","Ago","Set","Out","Nov","Dez"]
    pivot = df_mensal.pivot(index="ano", columns="mes", values="total_chuva")
    pivot.columns = [MESES[m-1] for m in pivot.columns]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[
            [0.0,  "#EEF4FF"],
            [0.3,  "#89CFF0"],
            [0.6,  "#5B9BD5"],
            [0.85, "#E8A020"],
            [1.0,  "#C0392B"],
        ],
        hovertemplate="<b>%{y} – %{x}</b><br>%{z:.1f} mm<extra></extra>",
        colorbar=dict(
            title=dict(text="mm", font=dict(color=COR["azul_esc"], size=12)),
            tickfont=dict(color=COR["cinza"]),
            outlinecolor=COR["borda"],
            outlinewidth=1,
        ),
    ))
    fig.update_layout(**LAYOUT_BASE, title="Mapa de Calor — Chuva Mensal (mm)")
    return _axes(fig, "Mês", "Ano")


# ── 4. Junho ao longo dos anos ────────────────────────────────────────────────
def grafico_junho(df_junho: pd.DataFrame) -> go.Figure:
    flag_cores = [COR["vermelho"], COR["amarelo"], COR["verde"], COR["azul"]]
    bar_colors = [flag_cores[i % 4] for i in range(len(df_junho))]

    fig = go.Figure(go.Bar(
        x=df_junho["ano"], y=df_junho["chuva_junho"],
        marker_color=bar_colors,
        marker_line_color="white",
        marker_line_width=1.5,
        hovertemplate="<b>Junho %{x}</b><br>%{y:.1f} mm<extra></extra>",
    ))
    fig.update_layout(**LAYOUT_BASE, title="Chuva em Junho — O Mês do São João")
    return _axes(fig, "Ano", "Precipitação em Junho (mm)")


# ── 5. Boxplot por mês ────────────────────────────────────────────────────────
def grafico_boxplot(df: pd.DataFrame) -> go.Figure:
    MESES_D = {1:"Jan",2:"Fev",3:"Mar",4:"Abr",5:"Mai",6:"Jun",
               7:"Jul",8:"Ago",9:"Set",10:"Out",11:"Nov",12:"Dez"}
    fig = go.Figure()
    for mes, nome in MESES_D.items():
        cor = COR["amarelo"] if mes == 6 else COR["azul_bebe"]
        dados = df[df["mes"] == mes]["precipitacao_mm"]
        fig.add_trace(go.Box(
            y=dados, name=nome,
            marker_color=cor,
            line_color=COR["azul_esc"],
            fillcolor=f"rgba(137,207,240,0.25)" if mes != 6 else "rgba(232,160,32,0.25)",
            showlegend=False,
            hovertemplate=f"<b>{nome}</b><br>%{{y:.1f}} mm<extra></extra>",
        ))
    fig.update_layout(**LAYOUT_BASE, title="Distribuição Diária de Chuva por Mês")
    return _axes(fig, "Mês", "Precipitação Diária (mm)")
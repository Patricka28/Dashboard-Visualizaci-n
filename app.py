import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import time

# --------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------
st.set_page_config(
    page_title="Bank Transactions Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# ESTADO DEL TEMA
# --------------------------------------------------
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# --------------------------------------------------
# PALETAS DE COLOR POR TEMA
# --------------------------------------------------
DARK = {
    "bg_base":        "#080c14",
    "bg_card":        "#0d1320",
    "bg_card_hover":  "#111827",
    "bg_sidebar":     "#060a10",
    "border":         "#1e2d45",
    "border_bright":  "#2a4060",
    "text_primary":   "#e8f4fd",
    "text_secondary": "#7b9ab8",
    "text_muted":     "#3a5068",
    "accent_cyan":    "#00e5ff",
    "accent_blue":    "#4fc3f7",
    "accent_green":   "#00e676",
    "accent_pink":    "#f06292",
    "plotly_tpl":     "plotly_dark",
    "grid_color":     "#0d1a2a",
    "tick_color":     "#3a5068",
    "title_color":    "#e8f4fd",
    "font_color":     "#7b9ab8",
    "legend_bg":      "rgba(13,19,32,0.85)",
    "map_style":      "carto-darkmatter",
    "pie_line":       "#080c14",
    "fill_alpha":     "rgba(0,229,255,0.06)",
    "rt_fill":        "rgba(0,229,255,0.05)",
    "footer_color":   "#3a5068",
}

LIGHT = {
    "bg_base":        "#f0f4f8",
    "bg_card":        "#ffffff",
    "bg_card_hover":  "#f7fafc",
    "bg_sidebar":     "#e8edf3",
    "border":         "#d0dbe8",
    "border_bright":  "#a0b4c8",
    "text_primary":   "#1a2636",
    "text_secondary": "#4a6080",
    "text_muted":     "#8aa0b8",
    "accent_cyan":    "#0077aa",
    "accent_blue":    "#0099cc",
    "accent_green":   "#00875a",
    "accent_pink":    "#c0335a",
    "plotly_tpl":     "plotly_white",
    "grid_color":     "#e8edf3",
    "tick_color":     "#8aa0b8",
    "title_color":    "#1a2636",
    "font_color":     "#4a6080",
    "legend_bg":      "rgba(255,255,255,0.92)",
    "map_style":      "carto-positron",
    "pie_line":       "#f0f4f8",
    "fill_alpha":     "rgba(0,119,170,0.06)",
    "rt_fill":        "rgba(0,119,170,0.05)",
    "footer_color":   "#8aa0b8",
}

T = DARK if st.session_state.dark_mode else LIGHT
slider_text_color = "#000" if st.session_state.dark_mode else "#fff"

# --------------------------------------------------
# CSS DINÁMICO
# --------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

    html, body, .stApp {{
        background-color: {T['bg_base']} !important;
        font-family: 'DM Sans', sans-serif;
        color: {T['text_primary']};
        transition: background-color 0.3s, color 0.3s;
    }}
    [data-testid="stSidebar"] {{
        background-color: {T['bg_sidebar']} !important;
        border-right: 1px solid {T['border']} !important;
        transition: background-color 0.3s;
    }}
    [data-testid="stSidebar"] * {{ color: {T['text_primary']} !important; }}

    #MainMenu, footer, header {{ visibility: hidden; }}
    .block-container {{
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        max-width: 1400px !important;
    }}

    h1 {{
        font-family: 'Space Mono', monospace !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: {T['accent_cyan']} !important;
        letter-spacing: -0.5px;
        padding-bottom: 0.25rem;
        border-bottom: 1px solid {T['border']};
        margin-bottom: 1.2rem !important;
    }}
    h2 {{
        font-family: 'Space Mono', monospace !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        color: {T['accent_blue']} !important;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }}
    h3 {{
        font-family: 'Space Mono', monospace !important;
        color: {T['text_secondary']} !important;
        font-size: 0.85rem !important;
        letter-spacing: 1px;
    }}
    [data-testid="metric-container"] {{
        background: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        border-radius: 10px !important;
        padding: 20px 24px !important;
        transition: border-color 0.2s, background 0.2s;
    }}
    [data-testid="metric-container"]:hover {{
        border-color: {T['border_bright']} !important;
        background: {T['bg_card_hover']} !important;
    }}
    [data-testid="stMetricLabel"] p {{
        font-family: 'Space Mono', monospace !important;
        font-size: 0.7rem !important;
        text-transform: uppercase;
        letter-spacing: 2px;
        color: {T['text_secondary']} !important;
    }}
    [data-testid="stMetricValue"] {{
        font-family: 'Space Mono', monospace !important;
        font-size: 1.6rem !important;
        color: {T['text_primary']} !important;
    }}
    .stPlotlyChart {{
        background: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        border-radius: 10px !important;
        padding: 12px !important;
        margin-bottom: 1rem !important;
    }}
    .stSlider [data-baseweb="slider"] {{ padding: 0 6px; }}
    .stSlider [data-testid="stThumbValue"] {{
        font-family: 'Space Mono', monospace !important;
        background: {T['accent_cyan']} !important;
        color: {slider_text_color} !important;
        border-radius: 4px;
    }}
    .stDateInput input {{
        background: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        color: {T['text_primary']} !important;
        border-radius: 6px !important;
        font-family: 'Space Mono', monospace !important;
        font-size: 0.8rem !important;
    }}
    .stAlert {{
        background: rgba(0, 200, 100, 0.07) !important;
        border: 1px solid rgba(0, 200, 100, 0.25) !important;
        border-radius: 8px !important;
    }}
    hr {{ border-color: {T['border']} !important; margin: 2rem 0 !important; }}
    .stSelectbox > div > div {{
        background: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        color: {T['text_primary']} !important;
    }}
    .stCaption {{
        color: {T['text_muted']} !important;
        font-family: 'Space Mono', monospace !important;
        font-size: 0.7rem !important;
        letter-spacing: 1px;
    }}
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: {T['bg_base']}; }}
    ::-webkit-scrollbar-thumb {{ background: {T['border_bright']}; border-radius: 3px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: {T['accent_blue']}; }}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPERS
# --------------------------------------------------
COLORS = [T["accent_cyan"], T["accent_blue"], T["accent_green"], "#ffb300", T["accent_pink"], "#b388ff"]

def get_plotly_layout(height=None):
    layout = dict(
        template="none",
        paper_bgcolor=T["bg_card"],
        plot_bgcolor=T["bg_card"],
        font=dict(family="DM Sans, sans-serif", color=T["font_color"]),
        title_font=dict(family="Space Mono, monospace", color=T["title_color"], size=13),
        margin=dict(l=16, r=16, t=48, b=16),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor=T["border"],
            borderwidth=1,
            font=dict(size=11, color=T["text_secondary"]),
        ),
        colorway=COLORS,
    )
    if height:
        layout["height"] = height
    return layout

def get_axis_style():
    return dict(
        gridcolor=T["grid_color"],
        linecolor=T["border"],
        tickfont=dict(size=10, color=T["tick_color"]),
        tickcolor=T["border"],
        zeroline=False,
        showline=True,
    )

def style_fig(fig, title=None, **extra_layout):
    layout = get_plotly_layout()
    if title:
        layout["title"] = dict(
            text=title,
            font=dict(family="Space Mono, monospace", color=T["title_color"], size=13)
        )
    layout.update(extra_layout)
    fig.update_layout(**layout)
    fig.update_xaxes(**get_axis_style())
    fig.update_yaxes(**get_axis_style())
    return fig

def kpi_card(col, label, value, accent_color, icon=""):
    col.markdown(f"""
    <div style="
        background:{T['bg_card']};
        border:1px solid {T['border']};
        border-top:3px solid {accent_color};
        border-radius:10px;
        padding:20px 22px 16px;
        transition:all 0.3s;
    ">
        <p style="font-family:'Space Mono',monospace;font-size:0.65rem;
                  text-transform:uppercase;letter-spacing:2px;
                  color:{T['text_secondary']};margin:0 0 8px 0">{icon} {label}</p>
        <p style="font-family:'Space Mono',monospace;font-size:1.55rem;
                  color:{accent_color};margin:0;font-weight:700">{value}</p>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# CARGA DE DATOS
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("transactions.csv")
    df["Date"] = pd.to_datetime(df["Date"], format="%d-%b-%Y")
    for col in ["Deposits", "Withdrawls", "Balance"]:
        df[col] = (
            df[col].astype(str)
            .str.replace(",", "", regex=False)
            .astype(float)
        )
    return df

df = load_data()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:
    st.markdown(f"""
    <div style="padding:8px 0 16px;border-bottom:1px solid {T['border']};margin-bottom:20px;">
        <p style="font-family:'Space Mono',monospace;font-size:0.65rem;
                  letter-spacing:3px;color:{T['text_muted']};margin:0 0 4px">SISTEMA</p>
        <p style="font-family:'Space Mono',monospace;font-size:1.1rem;
                  color:{T['accent_cyan']};margin:0;font-weight:700">BANK//DASH</p>
        <p style="font-family:'Space Mono',monospace;font-size:0.65rem;
                  color:{T['text_muted']};margin:4px 0 0">v2.0 · Análisis Big Data</p>
    </div>
    """, unsafe_allow_html=True)

    # ── SWITCH DE TEMA ──
    icon  = "🌙" if st.session_state.dark_mode else "☀️"
    label = "Modo oscuro" if st.session_state.dark_mode else "Modo claro"

    col_icon, col_toggle = st.columns([1, 2])
    with col_icon:
        st.markdown(
            f"<p style='font-size:1.4rem;margin:8px 0 0;text-align:center'>{icon}</p>",
            unsafe_allow_html=True
        )
    with col_toggle:
        new_val = st.toggle(label, value=st.session_state.dark_mode, key="theme_toggle")
        if new_val != st.session_state.dark_mode:
            st.session_state.dark_mode = new_val
            st.rerun()

    st.markdown(f"<hr style='border-color:{T['border']};margin:16px 0'>", unsafe_allow_html=True)

    st.markdown(
        f"<p style='font-family:Space Mono,monospace;font-size:0.75rem;font-weight:700;"
        f"color:{T['text_secondary']};letter-spacing:1px;margin:0 0 8px'>🔎 FILTROS</p>",
        unsafe_allow_html=True
    )

    min_date = df["Date"].min()
    max_date = df["Date"].max()

    date_range = st.date_input(
        "Rango de fechas",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    st.markdown(f"<hr style='border-color:{T['border']};margin:16px 0'>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-family:'Space Mono',monospace;font-size:0.65rem;color:{T['text_muted']};line-height:1.8">
        <p style="margin:0">REGISTROS TOTALES</p>
        <p style="color:{T['accent_cyan']};font-size:1rem;margin:2px 0 12px">{len(df):,}</p>
        <p style="margin:0">RANGO TEMPORAL</p>
        <p style="color:{T['accent_blue']};font-size:0.75rem;margin:2px 0">
            {min_date.strftime('%b %Y')} → {max_date.strftime('%b %Y')}
        </p>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# TÍTULO PRINCIPAL
# --------------------------------------------------
st.markdown(f"""
<div style="display:flex;align-items:center;gap:12px;margin-bottom:4px">
    <div style="width:4px;height:40px;
                background:linear-gradient(180deg,{T['accent_cyan']},{T['accent_blue']});
                border-radius:2px;flex-shrink:0"></div>
    <div>
        <p style="font-family:'Space Mono',monospace;font-size:0.65rem;letter-spacing:3px;
                  color:{T['text_muted']};margin:0">PANEL DE CONTROL</p>
        <p style="font-family:'Space Mono',monospace;font-size:1.5rem;
                  color:{T['text_primary']};margin:0;font-weight:700">Bank Transactions Dashboard</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.success(f"✓  Archivo cargado correctamente — **{len(df):,}** registros disponibles")

# --------------------------------------------------
# FILTRO POR FECHA
# --------------------------------------------------
filtered_df = df[
    (df["Date"] >= pd.to_datetime(date_range[0])) &
    (df["Date"] <= pd.to_datetime(date_range[1]))
]

# --------------------------------------------------
# KPIs
# --------------------------------------------------
st.markdown("## 📊 Indicadores Clave")

c1, c2, c3, c4 = st.columns(4)
total_dep   = filtered_df["Deposits"].sum()
total_wit   = filtered_df["Withdrawls"].sum()
balance_fin = filtered_df.iloc[-1]["Balance"]
net_flow    = total_dep - total_wit

kpi_card(c1, "Total Depósitos",  f"${total_dep:,.0f}",   T["accent_cyan"],  "↑")
kpi_card(c2, "Total Retiros",    f"${total_wit:,.0f}",   T["accent_pink"],  "↓")
kpi_card(c3, "Balance Final",    f"${balance_fin:,.0f}", T["accent_blue"],  "◈")
kpi_card(c4, "Flujo Neto",       f"${net_flow:,.0f}",
         T["accent_green"] if net_flow >= 0 else T["accent_pink"], "≈")

st.markdown("<br>", unsafe_allow_html=True)

# --------------------------------------------------
# EVOLUCIÓN DEL BALANCE
# --------------------------------------------------
st.markdown("## 📈 Evolución del Balance")

fig_balance = go.Figure()
fig_balance.add_trace(go.Scatter(
    x=filtered_df.sort_values("Date")["Date"],
    y=filtered_df.sort_values("Date")["Balance"],
    mode="lines",
    line=dict(color=T["accent_cyan"], width=2),
    fill="tozeroy",
    fillcolor=T["fill_alpha"],
    name="Balance",
    hovertemplate="<b>%{x|%d %b %Y}</b><br>Balance: $%{y:,.2f}<extra></extra>"
))
style_fig(fig_balance, "Balance a lo largo del tiempo")
st.plotly_chart(fig_balance, use_container_width=True)

# --------------------------------------------------
# FLUJO DE EFECTIVO
# --------------------------------------------------
st.markdown("## 💰 Flujo de Efectivo Diario")

daily = filtered_df.groupby("Date").agg(
    Deposits=("Deposits", "sum"),
    Withdrawals=("Withdrawls", "sum")
).reset_index()

fig_cashflow = go.Figure()
fig_cashflow.add_trace(go.Bar(
    x=daily["Date"], y=daily["Deposits"],
    name="Depósitos", marker_color=T["accent_green"], opacity=0.85,
    hovertemplate="<b>%{x|%d %b %Y}</b><br>Depósitos: $%{y:,.0f}<extra></extra>"
))
fig_cashflow.add_trace(go.Bar(
    x=daily["Date"], y=daily["Withdrawals"],
    name="Retiros", marker_color=T["accent_pink"], opacity=0.85,
    hovertemplate="<b>%{x|%d %b %Y}</b><br>Retiros: $%{y:,.0f}<extra></extra>"
))
style_fig(fig_cashflow, "Depósitos vs Retiros por día", barmode="group")
st.plotly_chart(fig_cashflow, use_container_width=True)

# --------------------------------------------------
# PIE + HEATMAP
# --------------------------------------------------
col_left, col_right = st.columns([1, 1.4])

with col_left:
    st.markdown("## 🧾 Tipos de Transacción")
    type_counts = filtered_df["Description"].value_counts().reset_index()
    type_counts.columns = ["Transaction Type", "Count"]

    fig_pie = go.Figure(go.Pie(
        labels=type_counts["Transaction Type"],
        values=type_counts["Count"],
        hole=0.55,
        marker=dict(colors=COLORS, line=dict(color=T["pie_line"], width=3)),
        textfont=dict(family="Space Mono, monospace", size=10),
        hovertemplate="<b>%{label}</b><br>%{value:,} transacciones (%{percent})<extra></extra>"
    ))
    fig_pie.add_annotation(
        text=f"<b>{type_counts['Count'].sum():,}</b><br><span style='font-size:10px'>total</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(family="Space Mono, monospace", size=14, color=T["text_primary"])
    )
    style_fig(fig_pie, "Distribución por tipo")
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.markdown("## 🔥 Mapa de Calor Temporal")
    heat_df = filtered_df.copy()
    heat_df["Month"] = heat_df["Date"].dt.month
    heat_df["DayOfWeek"] = heat_df["Date"].dt.day_name()
    ordered_days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    heat_df["DayOfWeek"] = pd.Categorical(heat_df["DayOfWeek"], categories=ordered_days, ordered=True)
    pivot_heat = heat_df.pivot_table(index="DayOfWeek", columns="Month", values="Deposits", aggfunc="count")

    heatmap_scale = (
        [[0, "#080c14"], [0.3, "#0d2a3d"], [0.7, "#00548a"], [1, "#00e5ff"]]
        if st.session_state.dark_mode else
        [[0, "#f0f4f8"], [0.3, "#b8d4e8"], [0.7, "#4a90c0"], [1, "#0077aa"]]
    )
    fig_heatmap = px.imshow(
        pivot_heat,
        color_continuous_scale=heatmap_scale,
        labels=dict(x="Mes", y="Día", color="Transacciones"),
        aspect="auto"
    )
    fig_heatmap.update_traces(hovertemplate="<b>%{y}</b> · Mes %{x}<br>Transacciones: %{z:,}<extra></extra>")
    style_fig(fig_heatmap, "Actividad por día y mes")
    st.plotly_chart(fig_heatmap, use_container_width=True)

# --------------------------------------------------
# BUBBLE CHART
# --------------------------------------------------
st.markdown("## 🫧 Volumen vs Monto por Tipo de Transacción")

bubble_df = (
    filtered_df.groupby("Description")
    .agg(
        transaction_count=("Description", "count"),
        total_deposits=("Deposits", "sum"),
        total_withdrawals=("Withdrawls", "sum")
    ).reset_index()
)
bubble_df["total_volume"] = bubble_df["total_deposits"] + bubble_df["total_withdrawals"]

fig_bubble = px.scatter(
    bubble_df,
    x="transaction_count", y="total_volume",
    size="total_volume", color="Description",
    hover_name="Description",
    color_discrete_sequence=COLORS,
    labels={"transaction_count": "Número de Transacciones", "total_volume": "Monto Total Movido ($)"}
)
fig_bubble.update_traces(
    marker=dict(opacity=0.8, line=dict(width=1, color=T["bg_base"])),
    hovertemplate="<b>%{hovertext}</b><br>Transacciones: %{x:,}<br>Monto total: $%{y:,.0f}<extra></extra>"
)
style_fig(fig_bubble, "Relación volumen / monto por categoría")
st.plotly_chart(fig_bubble, use_container_width=True)

# --------------------------------------------------
# MAPA GEOESPACIAL
# --------------------------------------------------
st.markdown("## 🌍 Distribución Geoespacial (Simulada)")

geo_df = filtered_df.copy()
np.random.seed(42)
geo_df["lat"] = np.random.uniform(19.0, 25.0, len(geo_df))
geo_df["lon"] = np.random.uniform(-103.0, -99.0, len(geo_df))
geo_df["amount"] = geo_df["Deposits"] + geo_df["Withdrawls"]

sample_size = st.slider(
    "Transacciones a mostrar en el mapa",
    min_value=1000, max_value=15000, value=5000, step=1000
)
geo_sample = geo_df.sample(sample_size, random_state=42)

fig_map = px.scatter_map(
    geo_sample, lat="lat", lon="lon",
    size="amount", color="Description",
    color_discrete_sequence=COLORS,
    zoom=4, height=520,
    hover_data={"Date": True, "Deposits": True, "Withdrawls": True, "lat": False, "lon": False}
)
fig_map.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=0, b=0),
    map_style=T["map_style"],
    legend=dict(bgcolor=T["legend_bg"], bordercolor=T["border"], borderwidth=1,
                font=dict(family="DM Sans", color=T["text_primary"], size=11))
)
st.plotly_chart(fig_map, use_container_width=True)

# --------------------------------------------------
# MONITOREO EN TIEMPO REAL
# --------------------------------------------------
st.markdown("## ⏱ Monitoreo en Tiempo Real (Simulado)")

col_kpi, col_chart = st.columns([1, 3])
kpi_box   = col_kpi.empty()
chart_box = col_chart.empty()

if "realtime_data" not in st.session_state:
    st.session_state.realtime_data = []

for i in range(20):
    new_value = int(np.random.randint(1000, 10000))
    st.session_state.realtime_data.append(new_value)

    delta = new_value - st.session_state.realtime_data[-2] if len(st.session_state.realtime_data) > 1 else 0
    delta_str   = f"+{delta:,}" if delta >= 0 else f"{delta:,}"
    delta_color = T["accent_green"] if delta >= 0 else T["accent_pink"]

    kpi_box.markdown(f"""
    <div style="background:{T['bg_card']};border:1px solid {T['border']};
                border-top:3px solid {T['accent_cyan']};border-radius:10px;
                padding:20px 18px;text-align:center;height:160px;
                display:flex;flex-direction:column;justify-content:center;margin-top:8px">
        <p style="font-family:'Space Mono',monospace;font-size:0.6rem;letter-spacing:2px;
                  color:{T['text_muted']};margin:0 0 8px">INTERVALO ACTUAL</p>
        <p style="font-family:'Space Mono',monospace;font-size:2rem;
                  color:{T['accent_cyan']};margin:0;font-weight:700">{new_value:,}</p>
        <p style="font-family:'Space Mono',monospace;font-size:0.75rem;
                  color:{delta_color};margin:6px 0 0">{delta_str} vs anterior</p>
    </div>
    """, unsafe_allow_html=True)

    rt_df = pd.DataFrame({
        "Intervalo": range(len(st.session_state.realtime_data)),
        "Transacciones": st.session_state.realtime_data
    })

    fig_rt = go.Figure()
    fig_rt.add_trace(go.Scatter(
        x=rt_df["Intervalo"], y=rt_df["Transacciones"],
        mode="lines+markers",
        line=dict(color=T["accent_cyan"], width=2),
        marker=dict(color=T["accent_cyan"], size=5, line=dict(color=T["bg_base"], width=2)),
        fill="tozeroy", fillcolor=T["rt_fill"],
        hovertemplate="Intervalo %{x}<br>Transacciones: %{y:,}<extra></extra>"
    ))
    rt_layout = get_plotly_layout(height=160)
    rt_layout["margin"] = dict(l=16, r=16, t=16, b=16)
    fig_rt.update_layout(**rt_layout)
    fig_rt.update_xaxes(**get_axis_style(), title=None)
    fig_rt.update_yaxes(**get_axis_style(), title=None)
    chart_box.plotly_chart(fig_rt, use_container_width=True)

    time.sleep(1)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("---")
st.markdown(f"""
<div style="display:flex;justify-content:space-between;align-items:center;
            font-family:'Space Mono',monospace;font-size:0.65rem;color:{T['footer_color']};">
    <span>BANK//DASH · Proyecto de Visualización Big Data</span>
    <span>Streamlit + Plotly + Pandas</span>
    <span>© Patricio</span>
</div>
""", unsafe_allow_html=True)
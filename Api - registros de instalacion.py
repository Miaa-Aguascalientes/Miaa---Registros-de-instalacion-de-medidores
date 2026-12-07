import datetime
import gc
import math
import re
import folium
from folium.plugins import Fullscreen, AntPath
import geopandas as gpd
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pyproj import Transformer
import requests
from shapely import wkt
from shapely.geometry import Point, Polygon
from sqlalchemy import create_engine
import streamlit as st
from streamlit_folium import st_folium

# ==============================================================================
# SECCIÓN 1: CONFIGURACIÓN GENERAL, ESTADO DE TEMA Y ESTILOS CSS DINÁMICOS
# ==============================================================================
st.set_page_config(
    page_title="Dashboard Instalación Medidores Inteligentes",
    page_icon="https://www.miaa.mx/favicon.ico",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "tema_oscuro" not in st.session_state:
    st.session_state["tema_oscuro"] = False

ES_OSCURO = bool(st.session_state["tema_oscuro"])
AZUL_TEXTO = "#60a5fa" if ES_OSCURO else "#0256d0"
COLOR_TAB_INACTIVA = "#93c5fd" if ES_OSCURO else "#0256d0"
COLOR_TAB_ACTIVA = "#60a5fa" if ES_OSCURO else "#023e8a"
COLOR_TAB_HOVER = "#bfdbfe" if ES_OSCURO else "#0256d0"

THEME = (
    {
        "modo": "oscuro",
        "app_bg": "#050a10",
        "text": "#f1f5f9",
        "text_muted": "#94a3b8",
        "sidebar_bg": "#081421",
        "sidebar_border": "#1e293b",
        "btn_bg": "#0b1a29",
        "btn_border": "#1e3a5f",
        "btn_hover_bg": "#102840",
        "btn_hover_border": AZUL_TEXTO,
        "btn_hover_text": AZUL_TEXTO,
        "border": "#1e293b",
        "border_soft": "#162232",
        "border_hover": AZUL_TEXTO,
        "tab_bg": "#081421",
        "tab_text": COLOR_TAB_INACTIVA,
        "tab_active_bg": "#0b1a29",
        "tab_active_text": COLOR_TAB_ACTIVA,
        "tab_active_border": COLOR_TAB_ACTIVA,
        "card_bg": "#0b1a29",
        "card_shadow": "0 4px 12px rgba(0, 0, 0, 0.45)",
        "card_hover_shadow": "0 8px 18px rgba(96, 165, 250, 0.14)",
        "card_shine": "rgba(96, 165, 250, 0.07)",
        "table_bg": "#0b1a29",
        "input_bg": "#0b1a29",
        "input_border": "#1e3a5f",
        "plotly_template": "plotly_dark",
        "plotly_font": "#f1f5f9",
        "plotly_grid": "#1e293b",
        "plotly_axis_line": "#334155",
        "pydeck_style": "dark",
        "pydeck_tip_bg": "rgba(11, 26, 41, 0.96)",
        "pydeck_tip_text": "#f1f5f9",
        "popup_bg": "#0b1a29",
        "popup_text": "#f1f5f9",
        "popup_border": "#1e3a5f",
        "popup_shadow": "0 4px 14px rgba(0, 0, 0, 0.6)",
        "anom_ok": "#10b981",
        "anom_warn": "#f59e0b",
        "legend_box_bg": "rgba(11, 26, 41, 0.95)",
        "legend_text_sec": "#cbd5e1",
        "bar_even": "#0284c7",
        "bar_odd": "#60a5fa",
        "pol_line": "#e2e8f0",
        "pol_hi_line": "#60a5fa",
        "pol_hi_fill": "#0284c7",
    }
    if ES_OSCURO
    else {
        "modo": "claro",
        "app_bg": "#ffffff",
        "text": "#0f172a",
        "text_muted": "#475569",
        "sidebar_bg": "#f8fafc",
        "sidebar_border": "#e2e8f0",
        "btn_bg": "#ffffff",
        "btn_border": "#cbd5e1",
        "btn_hover_bg": "#eff6ff",
        "btn_hover_border": "#0256d0",
        "btn_hover_text": "#0256d0",
        "border": "#e2e8f0",
        "border_soft": "#f1f5f9",
        "border_hover": "#93c5fd",
        "tab_bg": "#f8fafc",
        "tab_text": COLOR_TAB_INACTIVA,
        "tab_active_bg": "#ffffff",
        "tab_active_text": COLOR_TAB_ACTIVA,
        "tab_active_border": COLOR_TAB_ACTIVA,
        "card_bg": "#ffffff",
        "card_shadow": "0 2px 6px rgba(15, 23, 42, 0.05)",
        "card_hover_shadow": "0 6px 12px rgba(2, 86, 208, 0.12)",
        "card_shine": "rgba(2, 86, 208, 0.06)",
        "table_bg": "#ffffff",
        "input_bg": "#ffffff",
        "input_border": "#cbd5e1",
        "plotly_template": "plotly_white",
        "plotly_font": "#0f172a",
        "plotly_grid": "#e2e8f0",
        "plotly_axis_line": "#cbd5e1",
        "pydeck_style": "light",
        "pydeck_tip_bg": "rgba(255, 255, 255, 0.98)",
        "pydeck_tip_text": "#0f172a",
        "popup_bg": "#ffffff",
        "popup_text": "#0f172a",
        "popup_border": "#e2e8f0",
        "popup_shadow": "0 4px 12px rgba(15, 23, 42, 0.12)",
        "anom_ok": "#059669",
        "anom_warn": "#d97706",
        "legend_box_bg": "rgba(255, 255, 255, 0.95)",
        "legend_text_sec": "#334155",
        "bar_even": "#1e40af",
        "bar_odd": "#0256d0",
        "pol_line": "#0f172a",
        "pol_hi_line": "#0f172a",
        "pol_hi_fill": "#0256d0",
    }
)

dataframe_dark_filter_css = (
    """
    div[data-testid="stDataFrame"] canvas,
    div[data-testid="stDataFrame"] .dvn-scroller {
        filter: invert(0.93) hue-rotate(180deg) contrast(1.04) !important;
    }
    """
    if ES_OSCURO
    else ""
)

pill_bg_wrap = "#050a10" if ES_OSCURO else "#e2e8f0"
pill_border_wrap = "#1e3a5f" if ES_OSCURO else "#cbd5e1"
pill_active_bg = "#0284c7" if ES_OSCURO else "#3b6e9c"
pill_inactive_txt = "#cbd5e1" if ES_OSCURO else "#475569"

custom_style = f"""
    <style>
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

    :root {{
        --tab-text-color: {COLOR_TAB_INACTIVA};
        --tab-text-active: {COLOR_TAB_ACTIVA};
        --tab-bg-color: {"#0b1a29" if ES_OSCURO else "#f8fafc"};
        --tab-bg-active: {"#102840" if ES_OSCURO else "#ffffff"};
        --tab-bg-hover: {"#163452" if ES_OSCURO else "#eff6ff"};
    }}

    header[data-testid="stHeader"] {{visibility: hidden;}}
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    .stApp {{
        background-color: {THEME["app_bg"]} !important;
        color: {THEME["text"]} !important;
    }}

    [data-testid="stSidebar"] {{
        background-color: {THEME["sidebar_bg"]} !important;
        border-right: 1px solid {THEME["sidebar_border"]} !important;
        min-width: 260px !important;
        max-width: 320px !important;
        transform: none !important;
        visibility: visible !important;
    }}

    section[data-testid="stSidebar"] {{
        display: block !important;
    }}

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{
        color: {THEME["text"]} !important;
    }}

    /* Selector segmentado (Todos / Miaa / Externo) en barra lateral */
    [data-testid="stSidebar"] div[role="radiogroup"] {{
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: space-between !important;
        width: 100% !important;
        background-color: {pill_bg_wrap} !important;
        border: 1px solid {pill_border_wrap} !important;
        border-radius: 999px !important;
        padding: 3px !important;
        gap: 2px !important;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] > label {{
        flex: 1 1 0% !important;
        background-color: transparent !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 5px 8px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.18s ease !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {{
        display: none !important;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] > label p {{
        color: {pill_inactive_txt} !important;
        -webkit-text-fill-color: {pill_inactive_txt} !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        margin: 0 !important;
        line-height: 1.2 !important;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
        background-color: {pill_active_bg} !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.22) !important;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-weight: 700 !important;
    }}

    .stButton > button {{
        background-color: {THEME["btn_bg"]} !important;
        color: {THEME["text"]} !important;
        border: 1px solid {THEME["btn_border"]} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease;
    }}

    .stButton > button:hover {{
        background-color: {THEME["btn_hover_bg"]} !important;
        border-color: {THEME["btn_hover_border"]} !important;
        color: {THEME["btn_hover_text"]} !important;
    }}

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    input[type="text"],
    input[type="number"] {{
        background-color: {THEME["input_bg"]} !important;
        color: {THEME["text"]} !important;
        border-color: {THEME["input_border"]} !important;
    }}

    div[data-baseweb="select"] span,
    div[data-baseweb="select"] svg,
    div[data-baseweb="input"] input {{
        color: {THEME["text"]} !important;
        fill: {THEME["text"]} !important;
    }}

    ul[data-baseweb="menu"],
    div[data-baseweb="popover"] > div {{
        background-color: {THEME["card_bg"]} !important;
        color: {THEME["text"]} !important;
        border: 1px solid {THEME["border"]} !important;
    }}

    ul[data-baseweb="menu"] li {{
        background-color: {THEME["card_bg"]} !important;
        color: {THEME["text"]} !important;
    }}

    ul[data-baseweb="menu"] li:hover {{
        background-color: {THEME["btn_hover_bg"]} !important;
        color: {THEME["tab_active_text"]} !important;
    }}

    div[data-testid="stAlert"],
    div[data-testid="stAlertContainer"],
    div[role="alert"] {{
        background-color: {THEME["card_bg"]} !important;
        color: {THEME["text"]} !important;
        border: 1px solid {THEME["border"]} !important;
        border-radius: 8px !important;
    }}

    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] div,
    div[data-testid="stAlertContainer"] p,
    div[data-testid="stAlertContainer"] span,
    div[data-testid="stAlertContainer"] div,
    div[role="alert"] p,
    div[role="alert"] span,
    div[role="alert"] div {{
        color: {THEME["text"]} !important;
    }}

    [data-testid="collapsedControl"] {{ display: none !important; }}

    .block-container {{
        padding-top: 0.5rem !important;
        padding-bottom: 0.5rem !important;
        margin-top: -30px !important;
    }}

    .dashboard-header-flex {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 0px;
        margin-bottom: 8px;
        padding: 5px 0px;
        border-bottom: 1px solid {THEME["border"]};
        width: 100%;
    }}

    .dashboard-main-title {{
        font-size: 1.3rem;
        font-weight: 800;
        color: {THEME["tab_active_text"]};
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin: 0;
    }}

    .dashboard-subtitle-right {{
        color: {THEME["text_muted"]};
        font-size: 0.85rem;
        font-weight: 500;
        letter-spacing: 0.3px;
        white-space: nowrap;
    }}

    .section-title {{
        font-size: 12px;
        margin-bottom: 4px;
        font-weight: bold;
        color: {THEME["text"]};
    }}

    .section-title-lg {{
        font-size: 14px;
        font-weight: bold;
        margin-bottom: 6px;
        color: {THEME["text"]};
    }}

    .section-title-xl {{
        font-size: 16px;
        font-weight: bold;
        margin-bottom: 10px;
        color: {THEME["text"]};
    }}

    .etiqueta-azul-tema div[data-testid="stTextInput"] label,
    .etiqueta-azul-tema div[data-testid="stTextInput"] label *,
    .etiqueta-azul-tema div[data-testid="stSelectbox"] label,
    .etiqueta-azul-tema div[data-testid="stSelectbox"] label * {{
        color: {AZUL_TEXTO} !important;
        -webkit-text-fill-color: {AZUL_TEXTO} !important;
        font-weight: 700 !important;
    }}

    /* Tarjeta KPI con franja / cejita lateral redondeada del color del ícono */
    .metric-card {{
        --accent-color: #0284c7;
        background: {THEME["card_bg"]};
        border: 1px solid {THEME["border"]};
        padding: 8px 12px 8px 16px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 15px;
        box-shadow: {THEME["card_shadow"]};
        transition: all 0.25s ease;
        position: relative;
        overflow: hidden;
        height: 58px;
    }}

    .metric-card::after {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 5px;
        height: 100%;
        background-color: var(--accent-color);
        border-radius: 10px 0 0 10px;
        pointer-events: none;
    }}

    .metric-card:hover {{
        transform: translateY(-2px);
        border-color: var(--accent-color);
        box-shadow: {THEME["card_hover_shadow"]};
    }}

    .metric-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, {THEME["card_shine"]}, transparent);
        transition: 0.5s;
        pointer-events: none;
    }}

    .metric-card:hover::before {{
        left: 100%;
    }}

    .metric-icon-box {{
        font-size: 22px;
        display: flex;
        align-items: center;
        justify-content: center;
        min-width: 30px;
    }}

    .metric-content {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        overflow: hidden;
        width: 100%;
    }}

    .metric-title {{
        color: {THEME["text_muted"]};
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        line-height: 1.1;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}

    .metric-value {{
        color: {THEME["text"]};
        font-size: 17px;
        font-weight: 800;
        line-height: 1.2;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: {THEME["card_bg"]} !important;
        border: 1px solid {THEME["border"]} !important;
        border-radius: 12px !important;
        padding: 12px !important;
        box-shadow: {THEME["card_shadow"]} !important;
        transition: all 0.25s ease;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
        border-color: {THEME["border_hover"]} !important;
        box-shadow: {THEME["card_hover_shadow"]} !important;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid {THEME["border"]} !important;
        border-radius: 8px !important;
        background-color: {THEME["table_bg"]} !important;
        overflow: hidden !important;
    }}

    {dataframe_dark_filter_css}

    .js-plotly-plot .plotly .main-svg {{
        background: transparent !important;
    }}

    div[data-testid="stTabs"],
    .stTabs {{
        margin-top: 5px;
    }}

    div[data-testid="stTabs"] div[data-baseweb="tab-list"],
    div[data-testid="stTabs"] [role="tablist"],
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid {"#334155" if ES_OSCURO else "#cbd5e1"} !important;
        background-color: transparent !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"],
    div[data-testid="stTabs"] button[data-baseweb="tab"],
    div[data-testid="stTabs"] button[role="tab"],
    .stTabs [data-baseweb="tab"] {{
        background-color: var(--tab-bg-color) !important;
        border: 1px solid {"#1e3a5f" if ES_OSCURO else "#93c5fd"} !important;
        border-bottom: none !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 8px 14px !important;
        opacity: 1 !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"],
    div[data-testid="stTabs"] [data-testid="stTab"] *,
    div[data-testid="stTabs"] button[data-baseweb="tab"],
    div[data-testid="stTabs"] button[data-baseweb="tab"] *,
    div[data-testid="stTabs"] button[role="tab"],
    div[data-testid="stTabs"] button[role="tab"] *,
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] * {{
        color: {COLOR_TAB_INACTIVA} !important;
        -webkit-text-fill-color: {COLOR_TAB_INACTIVA} !important;
        opacity: 1 !important;
        font-weight: 600 !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"]:has(button[aria-selected="true"]),
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"],
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"],
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background-color: var(--tab-bg-active) !important;
        border-color: {COLOR_TAB_ACTIVA} !important;
        border-bottom: 2px solid {COLOR_TAB_ACTIVA} !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"]:has(button[aria-selected="true"]) *,
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] *,
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] *,
    .stTabs [data-baseweb="tab"][aria-selected="true"] * {{
        color: {COLOR_TAB_ACTIVA} !important;
        -webkit-text-fill-color: {COLOR_TAB_ACTIVA} !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"]:hover,
    div[data-testid="stTabs"] button[data-baseweb="tab"]:hover,
    div[data-testid="stTabs"] button[role="tab"]:hover,
    .stTabs [data-baseweb="tab"]:hover {{
        background-color: var(--tab-bg-hover) !important;
    }}

    div[data-testid="stTabs"] [data-testid="stTab"]:hover *,
    div[data-testid="stTabs"] button[data-baseweb="tab"]:hover *,
    div[data-testid="stTabs"] button[role="tab"]:hover *,
    .stTabs [data-baseweb="tab"]:hover * {{
        color: {COLOR_TAB_HOVER} !important;
        -webkit-text-fill-color: {COLOR_TAB_HOVER} !important;
        opacity: 1 !important;
    }}

    .periodo-header-title {{
        font-size: 13px;
        font-weight: 700;
        color: {THEME["text"]};
        margin: 0 0 4px 0;
        line-height: 1.25;
    }}
    </style>
"""
st.markdown(custom_style, unsafe_allow_html=True)


def _limpiar_sector(valor):
    s = str(valor).strip() if valor is not None else ""
    if not s or s.upper() in ("NAN", "NONE", "N/A"):
        return s
    m = re.search(r"(\d+)$", s)
    return m.group(1) if m else s


def render_metric_card(titulo, valor, icono_fa, color_icono):
    """
    Renderiza una tarjeta KPI (.metric-card) con la franja / cejita lateral
    izquierda redondeada del mismo color que el ícono.
    """
    return f"""
    <div class="metric-card" style="--accent-color: {color_icono};">
        <div class="metric-icon-box" style="color: {color_icono};">
            <i class="{icono_fa}"></i>
        </div>
        <div class="metric-content">
            <div class="metric-title">{titulo}</div>
            <div class="metric-value">{valor}</div>
        </div>
    </div>
    """


def aplicar_estilo_plotly(fig, **kwargs):
    base_layout = dict(
        template=THEME["plotly_template"],
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color=THEME["plotly_font"],
    )
    base_layout.update(kwargs)
    fig.update_layout(**base_layout)
    return fig


def render_grafico_barras_calendario(
    df_fuente,
    col_fecha_dt="fecha_dt",
    col_valor=None,
    titulo="Instalaciones por Día",
    key_prefix="graf_cal",
    height=230,
):
    """
    Renderiza todos los días de instalaciones disponibles en df_fuente
    (respetando el selector de fechas o filtros previos), con barras esbeltas
    redondeadas, líneas punteadas horizontales, etiquetas del eje X espaciadas
    automáticamente para evitar encimamientos y tooltip con fecha y día en español.
    """
    meses_cortos_es = {
        1: "ene", 2: "feb", 3: "mar", 4: "abr",
        5: "may", 6: "jun", 7: "jul", 8: "ago",
        9: "sep", 10: "oct", 11: "nov", 12: "dic",
    }
    dias_es = {
        0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
        4: "Viernes", 5: "Sábado", 6: "Domingo",
    }

    st.markdown(f"<p class='periodo-header-title'>{titulo}</p>", unsafe_allow_html=True)

    dt_series = pd.Series(dtype="datetime64[ns]")
    val_series = pd.Series(dtype="float64")

    if df_fuente is not None and not df_fuente.empty:
        if col_fecha_dt in df_fuente.columns:
            dt_tmp = pd.to_datetime(df_fuente[col_fecha_dt], errors="coerce")
            mask_valid = dt_tmp.notna()
            dt_series = dt_tmp[mask_valid]
            if col_valor and col_valor in df_fuente.columns:
                val_series = pd.to_numeric(df_fuente.loc[mask_valid, col_valor], errors="coerce").fillna(0.0)
            else:
                val_series = pd.Series(1.0, index=dt_series.index)

    color_barra = "#2b6cb0" if not ES_OSCURO else "#38bdf8"
    hover_bg = "#ffffff" if not ES_OSCURO else "#0b1a29"
    hover_txt = "#0f172a" if not ES_OSCURO else "#f1f5f9"
    hover_borde = "#e2e8f0" if not ES_OSCURO else "#1e3a5f"

    if not dt_series.empty:
        df_tmp_ag = pd.DataFrame({
            "fecha_d": dt_series.dt.date,
            "val_num": val_series.to_numpy(dtype=float),
        })
        df_cal = (
            df_tmp_ag.groupby("fecha_d", as_index=False)["val_num"]
            .sum()
            .sort_values("fecha_d")
            .reset_index(drop=True)
        )
    else:
        df_cal = pd.DataFrame({"fecha_d": [], "val_num": []})

    if df_cal.empty:
        df_cal = pd.DataFrame({"fecha_d": [datetime.date.today()], "val_num": [0.0]})

    df_cal["val_mostrar"] = np.where(
        np.isclose(df_cal["val_num"] % 1.0, 0.0),
        df_cal["val_num"].astype(int),
        df_cal["val_num"].round(2),
    )

    incluir_anio = any(d.year != df_cal["fecha_d"].iloc[-1].year for d in df_cal["fecha_d"])
    if incluir_anio:
        df_cal["etiqueta_x"] = [
            f"{d.day:02d} {meses_cortos_es[d.month]} {str(d.year)[-2:]}" for d in df_cal["fecha_d"]
        ]
    else:
        df_cal["etiqueta_x"] = [
            f"{d.day:02d} {meses_cortos_es[d.month]}" for d in df_cal["fecha_d"]
        ]

    df_cal["fecha_larga"] = [
        f"{d.day:02d}-{meses_cortos_es[d.month]}-{d.year} ({dias_es[d.weekday()]})"
        for d in df_cal["fecha_d"]
    ]

    n_dias = len(df_cal)
    max_etiquetas_visibles = 10
    if n_dias <= max_etiquetas_visibles:
        indices_ticks = list(range(n_dias))
    else:
        paso = max(1, math.ceil(n_dias / max_etiquetas_visibles))
        indices_ticks = list(range(0, n_dias, paso))
        if (n_dias - 1) - indices_ticks[-1] >= max(1, paso // 2):
            indices_ticks.append(n_dias - 1)

    tick_vals = [df_cal["etiqueta_x"].iloc[i] for i in indices_ticks]
    tick_text = [df_cal["etiqueta_x"].iloc[i] for i in indices_ticks]
    angulo_x = -30 if n_dias > 18 else 0
    margen_inferior = 34 if angulo_x != 0 else 24

    max_val = float(df_cal["val_num"].max()) if not df_cal.empty else 0.0
    y_top = max(max_val * 1.15, 10.0) if max_val > 0 else 10.0

    fig = go.Figure(
        go.Bar(
            x=df_cal["etiqueta_x"],
            y=df_cal["val_num"],
            width=0.38 if n_dias <= 45 else None,
            marker=dict(
                color=color_barra,
                cornerradius=3,
            ),
            customdata=np.stack(
                [df_cal["fecha_larga"].to_numpy(), df_cal["val_mostrar"].to_numpy()],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                f"<span style='color:{THEME['text_muted']}'>Instalaciones:</span> "
                f"<b style='color:{color_barra}'>%{{customdata[1]:,}}</b>"
                "<extra></extra>"
            ),
        )
    )

    aplicar_estilo_plotly(
        fig,
        margin=dict(t=10, b=margen_inferior, l=34, r=12),
        height=height,
        xaxis_title=None,
        yaxis_title=None,
        hovermode="x",
        hoverlabel=dict(
            bgcolor=hover_bg,
            bordercolor=hover_borde,
            font=dict(color=hover_txt, size=11),
            align="left",
        ),
        xaxis=dict(
            type="category",
            tickmode="array",
            tickvals=tick_vals,
            ticktext=tick_text,
            showgrid=False,
            showline=True,
            linecolor=THEME["plotly_grid"],
            tickfont=dict(size=9.5, color=THEME["text_muted"]),
            tickangle=angulo_x,
        ),
        yaxis=dict(
            range=[0, y_top],
            nticks=5,
            showgrid=True,
            gridcolor=THEME["plotly_grid"],
            griddash="dot",
            showline=False,
            zeroline=True,
            zerolinecolor=THEME["plotly_grid"],
            tickfont=dict(size=9.5, color=THEME["text_muted"]),
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"{key_prefix}_diaria_{n_dias}_{THEME['modo']}",
    )


# ==============================================================================
# SECCIÓN 2: CONEXIONES CACHEADAS Y CARGA DE DATOS (API Y BASE DE DATOS)
# ==============================================================================

BASE_URL = "https://prelec.miaa.mx"
URL_LOGIN_CORRECTA = "/auth/login"
URL_INSTALACIONES = "https://prelec.miaa.mx/msvc-tecnica/medidores/instalaciones"


def get_css_leaflet():
    return f"""
    <style>
        .leaflet-control-attribution {{
            display: none !important;
        }}
        .leaflet-popup-content-wrapper, .leaflet-popup-tip {{
            background-color: {THEME["popup_bg"]} !important;
            color: {THEME["popup_text"]} !important;
            border: 1px solid {THEME["popup_border"]} !important;
            box-shadow: {THEME["popup_shadow"]} !important;
        }}
    </style>
    """


@st.cache_resource
def get_mysql_engine():
    return create_engine(
        st.secrets["mysql"]["connection_string"],
        pool_pre_ping=True,
        pool_recycle=1800,
    )


@st.cache_resource
def get_postgres_engine():
    cfg = st.secrets["postgres"]
    conn_str = (
        f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}"
        f"@{cfg['host']}:{cfg['port']}/{cfg['database']}"
    )
    return create_engine(conn_str, pool_pre_ping=True, pool_recycle=1800)


@st.cache_data(ttl=300, show_spinner=False)
def cargar_datos_api():
    try:
        usuario = st.secrets["api"]["usuario"]
        password = st.secrets["api"]["password"]

        with requests.Session() as session:
            session.headers.update({"Content-Type": "application/json"})
            res_login = session.post(
                BASE_URL + URL_LOGIN_CORRECTA,
                json={"username": usuario, "password": password},
                timeout=15,
            )
            if res_login.status_code == 200:
                data_json = res_login.json()
                token = data_json.get("token") or data_json.get("access_token")
                if token:
                    res_inst = session.get(
                        URL_INSTALACIONES,
                        headers={"Authorization": f"Bearer {token}"},
                        timeout=30,
                    )
                    if res_inst.status_code == 200:
                        return res_inst.json()
        return None
    except Exception as e:
        print(f"Error en cargar_datos_api: {e}")
        return None


@st.cache_data(ttl=600, show_spinner=False)
def cargar_metas_db():
    try:
        engine = get_mysql_engine()
        query = """
            SELECT 
                Colonia_ATL, 
                Usuarios_Reales, 
                Usuarios_con_medidor_inteligente, 
                Usuarios_nueva_instalacion, 
                Poligono_de_instalacion 
            FROM Diccionario_instalacion_medidores
        """
        return pd.read_sql(query, con=engine)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=600, show_spinner=False)
def cargar_poligonos_db():
    try:
        engine = get_mysql_engine()
        query = """
            SELECT 
                FID, 
                Sector_comercial, 
                Vertice, 
                coord, 
                Orden_inst, 
                Area_km2, 
                Medidores 
            FROM Diccionario_poligonos_instalacion
        """
        return pd.read_sql(query, con=engine)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def get_poligonos_inst_mr_pg():
    query_esquema = """
        SELECT 
            ST_AsText(geom) AS geom_wkt,
            id,
            fid,
            "CVEGEO",
            "CP",
            "FECHA_ACT",
            "NOM_ASEN",
            "TIPO",
            "NOMBRE_COM",
            "Sector",
            "Distrito",
            "Col_atl",
            "USUARIO",
            "POBTOT",
            "VIVTOT",
            "VIVTOT_2",
            "MR",
            "Sector_comercial",
            "Orden_inst",
            "Medidores",
            area_km2,
            vertice
        FROM "Usuarios"."Poligono_inst_MR — colonias_mr60k"
        WHERE geom IS NOT NULL
    """
    query_sin_esquema = """
        SELECT 
            ST_AsText(geom) AS geom_wkt,
            id,
            fid,
            "CVEGEO",
            "CP",
            "FECHA_ACT",
            "NOM_ASEN",
            "TIPO",
            "NOMBRE_COM",
            "Sector",
            "Distrito",
            "Col_atl",
            "USUARIO",
            "POBTOT",
            "VIVTOT",
            "VIVTOT_2",
            "MR",
            "Sector_comercial",
            "Orden_inst",
            "Medidores",
            area_km2,
            vertice
        FROM "Poligono_inst_MR — colonias_mr60k"
        WHERE geom IS NOT NULL
    """
    try:
        engine = get_postgres_engine()
        try:
            df_pg = pd.read_sql(query_esquema, con=engine)
        except Exception:
            df_pg = pd.read_sql(query_sin_esquema, con=engine)

        if not df_pg.empty and "geom_wkt" in df_pg.columns:
            df_pg = df_pg.dropna(subset=["geom_wkt"])
            if not df_pg.empty:
                geometries = [wkt.loads(g) for g in df_pg["geom_wkt"]]
                cols_attr = [c for c in df_pg.columns if c != "geom_wkt"]
                gdf = gpd.GeoDataFrame(
                    df_pg[cols_attr],
                    geometry=geometries,
                    crs="EPSG:32613",
                ).to_crs(epsg=4326)
                return gdf
    except Exception as e:
        print(f"Error cargando Poligono_inst_MR — colonias_mr60k: {e}")
    return None


@st.cache_data(ttl=600, show_spinner=False)
def cargar_tipos_instalacion_db():
    try:
        engine = get_mysql_engine()
        query = "SELECT ID, tipo_instalacion FROM Diccionario_tipo_instalacion"
        return pd.read_sql(query, con=engine)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=600, show_spinner=False)
def cargar_anomalias_db():
    try:
        engine = get_mysql_engine()
        query = "SELECT ID, anomalia FROM Diccionario_anomalias"
        return pd.read_sql(query, con=engine)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=600, show_spinner=False)
def cargar_google_sheets_interno():
    try:
        sheet_id = "1Ovj2DZ19Y8H4BtamnVwB71c2dyHC3dyVmau-tMbWre8"
        url_csv = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet=Instalaciones"
        return pd.read_csv(url_csv)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=600, show_spinner=False)
def cargar_usuarios_miaa_conmedidor_db():
    query_esquema = """
        SELECT 
            "Nombre",
            "Predio_Viv",
            "_Serie",
            "Medidor",
            "Colonia",
            etapa,
            ST_X(geom) AS utm_x,
            ST_Y(geom) AS utm_y
        FROM "Usuarios"."usuarios_miaa_conmedidor"
        WHERE etapa::text IN ('1', '2', 'etapa 1', 'etapa 2')
    """
    query_sin_esquema = """
        SELECT 
            "Nombre",
            "Predio_Viv",
            "_Serie",
            "Medidor",
            "Colonia",
            etapa,
            ST_X(geom) AS utm_x,
            ST_Y(geom) AS utm_y
        FROM usuarios_miaa_conmedidor
        WHERE etapa::text IN ('1', '2', 'etapa 1', 'etapa 2')
    """
    try:
        engine = get_postgres_engine()
        try:
            df_pg = pd.read_sql(query_esquema, con=engine)
        except Exception:
            df_pg = pd.read_sql(query_sin_esquema, con=engine)

        if not df_pg.empty and "utm_x" in df_pg.columns and "utm_y" in df_pg.columns:
            utm_x = pd.to_numeric(df_pg["utm_x"], errors="coerce").to_numpy()
            utm_y = pd.to_numeric(df_pg["utm_y"], errors="coerce").to_numpy()
            valid_mask = np.isfinite(utm_x) & np.isfinite(utm_y)
            lats = np.full(len(df_pg), np.nan, dtype=np.float64)
            lons = np.full(len(df_pg), np.nan, dtype=np.float64)

            if np.any(valid_mask):
                transformer = Transformer.from_crs("EPSG:32613", "EPSG:4326", always_xy=True)
                lon_vals, lat_vals = transformer.transform(utm_x[valid_mask], utm_y[valid_mask])
                lons[valid_mask] = lon_vals
                lats[valid_mask] = lat_vals

            df_pg["lat_calc"] = lats
            df_pg["lon_calc"] = lons
            df_pg.drop(columns=["utm_x", "utm_y"], inplace=True, errors="ignore")
        else:
            df_pg["lat_calc"] = np.nan
            df_pg["lon_calc"] = np.nan

        return df_pg
    except Exception as e:
        print(f"Error al cargar usuarios_miaa_conmedidor: {e}")
        return pd.DataFrame(columns=["lat_calc", "lon_calc"])


@st.cache_data(ttl=3600, show_spinner=False)
def get_todas_las_colonias():
    query = """
        SELECT ST_AsText(geom) as geom_wkt, Col_atl, Sector, Distrito
        FROM Diccionario_colonias
    """
    try:
        engine = get_mysql_engine()
        df_col = pd.read_sql(query, con=engine)
        if not df_col.empty and "geom_wkt" in df_col.columns:
            df_col = df_col.dropna(subset=["geom_wkt"])
            if not df_col.empty:
                geometries = [wkt.loads(g) for g in df_col["geom_wkt"]]
                gdf = gpd.GeoDataFrame(
                    df_col[["Col_atl", "Sector", "Distrito"]],
                    geometry=geometries,
                    crs="EPSG:32613",
                ).to_crs(epsg=4326)
                return gdf
    except Exception as e:
        print(f"Error cargando polígonos de colonias: {e}")
    return None


@st.cache_data(ttl=300, show_spinner=False)
def construir_df_principal(raw_data):
    if not raw_data:
        return pd.DataFrame()

    if isinstance(raw_data, dict):
        lista_registros = []
        for v in raw_data.values():
            if isinstance(v, list):
                lista_registros.extend(v)
            elif isinstance(v, dict):
                lista_registros.append(v)
        df_base = pd.DataFrame(lista_registros) if lista_registros else pd.DataFrame([raw_data])
    else:
        df_base = pd.DataFrame(raw_data if isinstance(raw_data, list) else [raw_data])

    if df_base.empty:
        return df_base

    cols_pesadas = [
        c for c in df_base.columns
        if "foto" in c.lower() or "imagen" in c.lower() or "base64" in c.lower()
    ]
    if cols_pesadas:
        df_base.drop(columns=cols_pesadas, inplace=True, errors="ignore")

    if "fechaRegistro" in df_base.columns:
        df_base["fecha_dt"] = pd.to_datetime(df_base["fechaRegistro"], errors="coerce")
    else:
        df_base["fecha_dt"] = pd.NaT

    if "usuarioNombre" not in df_base.columns:
        df_base["usuarioNombre"] = "NO ESPECIFICADO"
    else:
        df_base["usuarioNombre"] = (
            df_base["usuarioNombre"].fillna("NO ESPECIFICADO").astype(str).str.strip().str.upper()
        )

    if "usuarioExterno" not in df_base.columns:
        df_base["usuarioExterno"] = False
    else:
        df_base["usuarioExterno"] = df_base["usuarioExterno"].fillna(False).astype(bool)

    df_base["latitud"] = (
        pd.to_numeric(df_base["latitud"], errors="coerce").astype("float32")
        if "latitud" in df_base.columns
        else np.nan
    )
    df_base["longitud"] = (
        pd.to_numeric(df_base["longitud"], errors="coerce").astype("float32")
        if "longitud" in df_base.columns
        else np.nan
    )

    col_p = next((c for c in ["predio", "numeroPredio"] if c in df_base.columns), None)
    col_u = next((c for c in ["unidad", "numeroUnidad"] if c in df_base.columns), None)

    if col_p:
        s_p = (
            df_base[col_p]
            .fillna("0")
            .astype(str)
            .str.strip()
            .str.replace(r"\.0$", "", regex=True)
        )
        s_p = np.where(s_p.isin(["nan", "None", "", "nat"]), "0", s_p)
    else:
        s_p = np.full(len(df_base), "0")

    if col_u:
        s_u = (
            df_base[col_u]
            .fillna("0")
            .astype(str)
            .str.strip()
            .str.replace(r"\.0$", "", regex=True)
        )
        s_u = np.where(s_u.isin(["nan", "None", "", "nat"]), "0", s_u)
    else:
        s_u = np.full(len(df_base), "0")

    df_base["predio_viv"] = pd.Series(s_p, index=df_base.index) + "-" + pd.Series(s_u, index=df_base.index)

    return df_base


@st.cache_data(ttl=600, show_spinner=False)
def calcular_conteo_por_fid(fids_tuple, coords_tuple, poligonos_coords_tuple):
    conteo = {f_id: 0 for f_id in fids_tuple}
    if not poligonos_coords_tuple or not coords_tuple:
        return conteo

    polys = []
    for f_id, coords in poligonos_coords_tuple:
        try:
            poly_geom = Polygon(coords)
            if not poly_geom.is_valid:
                poly_geom = poly_geom.buffer(0)
            polys.append((f_id, poly_geom, poly_geom.bounds))
        except Exception:
            pass

    for lat_v, lon_v in coords_tuple:
        pt = Point(float(lat_v), float(lon_v))
        for f_id, poly, (minx, miny, maxx, maxy) in polys:
            if minx <= lat_v <= maxx and miny <= lon_v <= maxy:
                if poly.contains(pt):
                    conteo[f_id] += 1
                    break
    return conteo

@st.cache_data(ttl=600, show_spinner=False)
def cargar_levantamientos_pg():
    sql_lev = """
        SELECT
            fid,
            "medidorId",
            serie,
            toma,
            domicilio,
            colonia,
            latitud,
            longitud,
            "precisionGps",
            "ajusteManual",
            observaciones,
            "usuarioNombre",
            "fechaRegistro",
            activo,
            "Predio_Viv",
            "Latitud",
            "Longitud",
            ST_AsText(geom) AS geom_wkt
        FROM "Usuarios"."levantamientos"
    """
    sql_lev_fallback = """
        SELECT *, ST_AsText(geom) AS geom_wkt
        FROM "Usuarios"."levantamientos"
    """
    try:
        engine = get_postgres_engine()
        try:
            df_lev = pd.read_sql(sql_lev, con=engine)
        except Exception:
            df_lev = pd.read_sql(sql_lev_fallback, con=engine)

        if df_lev is None or df_lev.empty:
            return None

        if "geom_wkt" in df_lev.columns:
            valid_wkt = df_lev["geom_wkt"].notna() & (df_lev["geom_wkt"].astype(str).str.strip() != "")
            geoms = [wkt.loads(g) if ok else None for g, ok in zip(df_lev["geom_wkt"], valid_wkt)]
            df_lev = df_lev.drop(columns=["geom_wkt"])
            gdf_lev = gpd.GeoDataFrame(df_lev, geometry=geoms, crs="EPSG:32613")
            return gdf_lev

        return df_lev
    except Exception as e:
        print(f"Error cargando levantamientos: {e}")
        return None    


# ==============================================================================
# SECCIÓN 3: FUNCIONES AUXILIARES PARA MAPAS (CLARO / OSCURO)
# ==============================================================================


def agregar_capas_base(m):
    api_key = "cb1_26ji_1_864817f3cb73c0bdbe0daccd"

    folium.TileLayer(
        tiles="OpenStreetMap",
        name="OpenStreetMap",
        max_zoom=19,
        show=not ES_OSCURO,
    ).add_to(m)

    folium.TileLayer(
        tiles=f"https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}.png?key={api_key}",
        name="Modo Oscuro (CARTO)",
        attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains="abcd",
        max_zoom=20,
        show=ES_OSCURO,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
        attr="Google Satellite",
        name="Satélite con Calles",
        max_zoom=20,
        show=False,
    ).add_to(m)

    folium.TileLayer(
        tiles=f"https://{{s}}.basemaps.cartocdn.com/rastertiles/light_all/{{z}}/{{x}}/{{y}}.png?key={api_key}",
        name="Vista Clara",
        attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains="abcd",
        max_zoom=20,
        show=False,
    ).add_to(m)

    Fullscreen(
        position="topright",
        title="Ampliar Mapa",
        cancel_title="Salir de pantalla completa",
    ).add_to(m)

    m.get_root().html.add_child(folium.Element(get_css_leaflet()))


def render_st_folium_seguro(mapa_obj, width=700, height=320, key="mapa_default"):
    return st_folium(
        mapa_obj,
        width=width,
        height=height,
        use_container_width=True,
        key=f"{key}_{THEME['modo']}",
        returned_objects=[],
    )


# ==============================================================================
# SECCIÓN 4: PROCESAMIENTO Y LIMPIEZA INICIAL DE DATOS
# ==============================================================================

if "datos_instalaciones" not in st.session_state:
    st.session_state["datos_instalaciones"] = cargar_datos_api()

raw_api_data = st.session_state.get("datos_instalaciones")
df = construir_df_principal(raw_api_data)

col_fecha_ref = "fechaRegistro" if "fechaRegistro" in df.columns else None
lat_centro, lon_centro = 21.8853, -102.2916

gdf_colonias = get_todas_las_colonias()
gdf_poligonos_mr = get_poligonos_inst_mr_pg()
df_metas = cargar_metas_db()
df_poligonos = cargar_poligonos_db()
df_anomalias_db = cargar_anomalias_db()
df_tipos_db = cargar_tipos_instalacion_db()

if not df_tipos_db.empty:
    dict_tipos_map = dict(
        zip(df_tipos_db["ID"].astype(str), df_tipos_db["tipo_instalacion"])
    )
else:
    dict_tipos_map = {
        "1": "CAJA DE VALVULAS",
        "2": "CUADRO DENTRO",
        "3": "CUADRO FUERA",
        "4": "REGISTRO",
        "5": "EMPOTRADO DENTRO",
        "6": "EMPOTRADO FUERA",
    }

if not df.empty:
    if "lugarInstalacionId" in df.columns:
        s_lugar = (
            df["lugarInstalacionId"]
            .fillna("")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
        )
        df["tipo_instalacion_nombre"] = s_lugar.map(dict_tipos_map).fillna("SIN ESPECIFICAR")
        del s_lugar
    else:
        df["tipo_instalacion_nombre"] = "SIN ESPECIFICAR"

    if not df_anomalias_db.empty:
        dict_anomalias_map = dict(
            zip(df_anomalias_db["ID"].astype(str), df_anomalias_db["anomalia"])
        )
    else:
        dict_anomalias_map = {}

    if "anomaliaId" in df.columns:
        s_anom = (
            df["anomaliaId"]
            .fillna("")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
        )
        df["anomalia_nombre"] = s_anom.map(dict_anomalias_map).fillna("SIN ANOMALÍA / REGULAR")
        del s_anom
    else:
        df["anomalia_nombre"] = "SIN ANOMALÍA / REGULAR"

if not df_metas.empty:
    for col_num in [
        "Usuarios_Reales",
        "Usuarios_con_medidor_inteligente",
        "Usuarios_nueva_instalacion",
    ]:
        if col_num in df_metas.columns:
            df_metas[col_num] = pd.to_numeric(
                df_metas[col_num].astype(str).str.replace(",", ""), errors="coerce"
            ).fillna(0)

    df_metas_valido = df_metas[df_metas["Usuarios_con_medidor_inteligente"] > 0]
else:
    df_metas_valido = pd.DataFrame()

# ==============================================================================
# SECCIÓN 5: CABECERA SUPERIOR DEL TÍTULO DE LA PÁGINA
# ==============================================================================

if not df.empty and "fecha_dt" in df.columns and not df["fecha_dt"].isna().all():
    hoy = df["fecha_dt"].max().date()
else:
    hoy = datetime.date.today()

fecha_actual_str = hoy.strftime("%d/%m/%Y")

st.markdown(
    f"""
    <div style="display: flex; justify-content: space-between; align-items: center; width: 100%; margin-bottom: 15px; padding-bottom: 8px; border-bottom: 1px solid {THEME["border"]};">
        <div style="width: 180px;"></div>
        <div style="flex-grow: 1; text-align: center;">
            <h1 style="color: {THEME["text"]}; font-size: 26px; margin: 0; font-weight: 800;">Dashboard instalación de medidores inteligentes</h1>
        </div>
        <div style="width: 180px; text-align: right; color: {THEME["text_muted"]}; font-size: 14px; font-weight: 500;">
            Actualizado al: {fecha_actual_str}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SECCIÓN 6: BARRA LATERAL (TEMA, FILTROS Y CONTROLES)
# ==============================================================================

logo_url = "https://raw.githubusercontent.com/Miaa-Aguascalientes/Logos/38504978c8f77a4dac38ad476f74dbdee6af2cad/LogoMIAA.svg"
st.sidebar.image(logo_url, use_container_width=True)


def alternar_tema():
    st.session_state["tema_oscuro"] = not st.session_state.get("tema_oscuro", False)


texto_btn_tema = "☀️ Cambiar a Tema Claro" if ES_OSCURO else "🌙 Cambiar a Tema Oscuro"
st.sidebar.button(
    texto_btn_tema,
    use_container_width=True,
    key="btn_toggle_tema",
    on_click=alternar_tema,
)

st.sidebar.subheader("Estado de Conexión API")

if st.sidebar.button("🔄 Reconectar API", use_container_width=True):
    st.cache_data.clear()
    st.session_state.pop("datos_instalaciones", None)
    gc.collect()
    res = cargar_datos_api()
    if res:
        st.session_state["datos_instalaciones"] = res
    st.rerun()

api_conectada = st.session_state.get("datos_instalaciones") is not None

if api_conectada:
    st.sidebar.markdown(
        f"""
        <div style="
            background-color: {THEME['card_bg']};
            color: {THEME['text']};
            border: 1px solid #16a34a;
            border-left: 4px solid #22c55e;
            border-radius: 8px;
            padding: 10px 12px;
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            font-weight: 600;
            box-shadow: {THEME['card_shadow']};
        ">
            <span style="color: #22c55e; font-size: 14px;">●</span>
            <span>API Conectada Correctamente</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.sidebar.markdown(
        f"""
        <div style="
            background-color: {THEME['card_bg']};
            color: {THEME['text']};
            border: 1px solid #dc2626;
            border-left: 4px solid #ef4444;
            border-radius: 8px;
            padding: 10px 12px;
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            font-weight: 600;
            box-shadow: {THEME['card_shadow']};
        ">
            <span style="color: #ef4444; font-size: 14px;">●</span>
            <span>Error de Conexión con la API</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.markdown("---")
st.sidebar.subheader("Periodo de Fechas")
opcion_periodo = st.sidebar.selectbox(
    "Seleccionar Rango",
    [
        "Este mes",
        "El mes pasado",
        "Últimos tres meses",
        "Últimos 6 meses",
        "Este año",
        "El año pasado",
    ],
    index=4,
)

if opcion_periodo == "Este mes":
    fecha_inicio = hoy.replace(day=1)
    fecha_fin = hoy
elif opcion_periodo == "El mes pasado":
    mes_anterior = hoy.replace(day=1) - pd.Timedelta(days=1)
    fecha_inicio = mes_anterior.replace(day=1)
    fecha_fin = mes_anterior
elif opcion_periodo == "Últimos tres meses":
    fecha_inicio = (pd.to_datetime(hoy) - pd.DateOffset(months=3)).date()
    fecha_fin = hoy
elif opcion_periodo == "Últimos 6 meses":
    fecha_inicio = (pd.to_datetime(hoy) - pd.DateOffset(months=6)).date()
    fecha_fin = hoy
elif opcion_periodo == "Este año":
    fecha_inicio = hoy.replace(month=1, day=1)
    fecha_fin = hoy
elif opcion_periodo == "El año pasado":
    fecha_inicio = hoy.replace(year=hoy.year - 1, month=1, day=1)
    fecha_fin = hoy.replace(year=hoy.year - 1, month=12, day=31)

st.sidebar.subheader("Tipo de Instalador")
filtro_personal_prin = st.sidebar.radio(
    "Tipo de Instalador",
    options=["Todos", "Miaa", "Externo"],
    index=0,
    horizontal=True,
    label_visibility="collapsed",
    key="seg_filtro_personal_principal",
)

st.sidebar.subheader("Polígonos")

lista_poligonos = []
if not df_metas_valido.empty and "Poligono_de_instalacion" in df_metas_valido.columns:
    lista_poligonos = sorted(
        [str(p) for p in df_metas_valido["Poligono_de_instalacion"].dropna().unique()],
        key=lambda x: int(x) if x.isdigit() else x,
    )

for p in lista_poligonos:
    if f"chk_pol_{p}" not in st.session_state:
        st.session_state[f"chk_pol_{p}"] = True

col_c1, col_c2 = st.sidebar.columns(2)
if col_c1.button("Marcar todos"):
    for p in lista_poligonos:
        st.session_state[f"chk_pol_{p}"] = True

if col_c2.button("Desmarcar"):
    for p in lista_poligonos:
        st.session_state[f"chk_pol_{p}"] = False

with st.sidebar.container(height=220):
    poligonos_seleccionados = []
    for pol in lista_poligonos:
        if st.checkbox(f"Polígono {pol}", key=f"chk_pol_{pol}"):
            poligonos_seleccionados.append(pol)

if not df_metas_valido.empty and "Poligono_de_instalacion" in df_metas_valido.columns:
    df_metas_filtrado = df_metas_valido[
        df_metas_valido["Poligono_de_instalacion"].astype(str).isin(poligonos_seleccionados)
    ]
else:
    df_metas_filtrado = df_metas_valido

if col_fecha_ref and not df.empty and not df["fecha_dt"].isna().all():
    fechas_dt = df["fecha_dt"].dt.date
    mask = (fechas_dt >= fecha_inicio) & (fechas_dt <= fecha_fin)
    df_filtrado = df.loc[mask]
else:
    df_filtrado = df

meta_total = (
    int(df_metas["Usuarios_nueva_instalacion"].sum())
    if not df_metas.empty and "Usuarios_nueva_instalacion" in df_metas.columns
    else len(df_filtrado)
)

# ==============================================================================
# SECCIÓN 6.5: PROCESAMIENTO GLOBAL DE POLÍGONOS DE INSTALACIÓN (Poligono_inst_MR — colonias_mr60k)
# ==============================================================================
poligonos_procesados = {}
lat_acumuladas, lon_acumuladas = [], []
poligonos_coords_list = []


def _extraer_anillos_geom(geom):
    if geom is None or geom.is_empty:
        return []
    rings = []
    if geom.geom_type == "Polygon":
        coords_lat_lon = [[float(y), float(x)] for x, y in geom.exterior.coords]
        if coords_lat_lon:
            rings.append(coords_lat_lon)
    elif geom.geom_type == "MultiPolygon":
        for poly in geom.geoms:
            if not poly.is_empty:
                coords_lat_lon = [[float(y), float(x)] for x, y in poly.exterior.coords]
                if coords_lat_lon:
                    rings.append(coords_lat_lon)
    return rings


if gdf_poligonos_mr is not None and not gdf_poligonos_mr.empty and "fid" in gdf_poligonos_mr.columns:
    gdf_mr_valid = gdf_poligonos_mr.dropna(subset=["fid", "geometry"]).copy()
    gdf_mr_valid["fid_str"] = gdf_mr_valid["fid"].apply(
        lambda x: str(int(float(x))) if str(x).replace(".", "", 1).isdigit() else str(x)
    )

    try:
        ordered_fid_strs = sorted(
            gdf_mr_valid["fid_str"].unique().tolist(),
            key=lambda x: float(x) if x.replace(".", "", 1).isdigit() else x,
        )
    except Exception:
        ordered_fid_strs = sorted(gdf_mr_valid["fid_str"].unique().tolist(), key=str)

    fids_disponibles = ordered_fid_strs

    for fid_str in fids_disponibles:
        sub_mr = gdf_mr_valid[gdf_mr_valid["fid_str"] == fid_str]
        if sub_mr.empty:
            continue

        sec_comercial = (
            sub_mr["Sector_comercial"].dropna().iloc[0]
            if "Sector_comercial" in sub_mr.columns and not sub_mr["Sector_comercial"].dropna().empty
            else "N/A"
        )
        area_val = (
            pd.to_numeric(sub_mr["area_km2"], errors="coerce").dropna().iloc[0]
            if "area_km2" in sub_mr.columns and not pd.to_numeric(sub_mr["area_km2"], errors="coerce").dropna().empty
            else 0.0
        )
        med_val = (
            pd.to_numeric(sub_mr["Medidores"], errors="coerce").fillna(0).sum()
            if "Medidores" in sub_mr.columns
            else 0
        )
        vert_val = (
            pd.to_numeric(sub_mr["vertice"], errors="coerce").fillna(0).sum()
            if "vertice" in sub_mr.columns
            else 0
        )

        rings_totales = []
        vertices_geom_total = 0
        for geom_item in sub_mr["geometry"]:
            rings_item = _extraer_anillos_geom(geom_item)
            for ring in rings_item:
                rings_totales.append(ring)
                vertices_geom_total += len(ring)
                for lat_c, lon_c in ring:
                    lat_acumuladas.append(lat_c)
                    lon_acumuladas.append(lon_c)

        if rings_totales:
            coordenadas_principales = rings_totales[0]
            vert_final = int(vert_val) if int(vert_val) > 0 else int(vertices_geom_total)

            poligonos_procesados[fid_str] = {
                "fid": fid_str,
                "coordenadas": coordenadas_principales,
                "rings": rings_totales,
                "sector": sec_comercial,
                "area": round(float(area_val), 2),
                "medidores_db": int(med_val),
                "vertis": vert_final,
            }
            for ring in rings_totales:
                if len(ring) >= 3:
                    poligonos_coords_list.append((fid_str, tuple((c[0], c[1]) for c in ring)))

elif not df_poligonos.empty:
    raw_fids_sucios = df_poligonos["FID"].dropna().unique().tolist()
    try:
        raw_fids = sorted(raw_fids_sucios, key=lambda x: float(x))
    except Exception:
        raw_fids = sorted(raw_fids_sucios, key=str)

    fids_disponibles = [
        str(int(float(f))) if str(f).replace(".", "", 1).isdigit() else str(f)
        for f in raw_fids
    ]

    fid_str_col = df_poligonos["FID"].astype(str)
    for raw_fid in raw_fids:
        fid_str = (
            str(int(float(raw_fid)))
            if str(raw_fid).replace(".", "", 1).isdigit()
            else str(raw_fid)
        )
        df_pol_sel = df_poligonos[fid_str_col.str.contains(fid_str, regex=False)]
        if df_pol_sel.empty:
            continue

        coordenadas_poligono = []
        df_ordenado = df_pol_sel.sort_values(by="Orden_inst", ascending=True)
        sec_comercial = (
            df_pol_sel["Sector_comercial"].iloc[0]
            if "Sector_comercial" in df_pol_sel.columns
            else "N/A"
        )
        area_val = (
            df_pol_sel["Area_km2"].iloc[0]
            if "Area_km2" in df_pol_sel.columns
            else 0
        )
        med_val = (
            df_pol_sel["Medidores"].iloc[0]
            if "Medidores" in df_pol_sel.columns
            else 0
        )

        for c_val in df_ordenado["coord"]:
            if pd.isna(c_val):
                continue
            c_str = str(c_val).strip()
            for char in ["[", "]", '"', "'", "POINT", "POLYGON"]:
                c_str = c_str.replace(char, "")
            pares = [p.strip() for p in c_str.split(",") if p.strip()]

            if len(pares) >= 2 and len(pares) % 2 == 0:
                for i in range(0, len(pares), 2):
                    try:
                        p1, p2 = float(pares[i]), float(pares[i + 1])
                        lat, lon = (p2, p1) if abs(p1) > abs(p2) else (p1, p2)
                        coordenadas_poligono.append([lat, lon])
                        lat_acumuladas.append(lat)
                        lon_acumuladas.append(lon)
                    except Exception:
                        pass

        if coordenadas_poligono:
            poligonos_procesados[fid_str] = {
                "fid": fid_str,
                "coordenadas": coordenadas_poligono,
                "rings": [coordenadas_poligono],
                "sector": sec_comercial,
                "area": area_val,
                "medidores_db": med_val,
                "vertis": len(coordenadas_poligono),
            }
            poligonos_coords_list.append((fid_str, tuple((c[0], c[1]) for c in coordenadas_poligono)))
else:
    fids_disponibles = []

# ==============================================================================
# SECCIÓN 7: ESTRUCTURA DE PESTAÑAS PRINCIPALES
# ==============================================================================

(
    tab_principal,
    tab_mapa_poligonos,
    tab_rutas_diarias,
    tab_anomalias,
    tab_tabla,
    tab_sheets_interno,
) = st.tabs([
    "📊 Dashboard Principal",
    "🗺️ Mapa Polígonos",
    "🛣️ Seguimiento Diario por Usuario / Ruta",
    "⚠️ Análisis de Anomalías",
    "📋 Tabla Base de Datos Completa",
    "📑 Registro de instalaciones interno",
])

# ------------------------------------------------------------------------------
# SECCIÓN 8 PESTAÑA: DASHBOARD PRINCIPAL
# ------------------------------------------------------------------------------
with tab_principal:
    import os as _os_lt
    import re as _re_lt
    import json as _json
    from sqlalchemy import create_engine as _create_engine_lt, text as _text_lt
    from streamlit.components.v1 import html as _components_html

    def _resolver_engine_pg_lotes():
        for store in (globals(), dict(st.session_state)):
            for var_name in (
                "engine_pg", "pg_engine", "ENGINE_PG", "engine_postgres",
                "db_engine", "engine_qgis", "pg_conn_engine", "con_pg", "engine",
            ):
                obj = store.get(var_name)
                if obj is not None and hasattr(obj, "connect"):
                    return obj
            for fn_name in (
                "get_pg_engine", "obtener_engine_pg", "get_engine_pg",
                "crear_engine_pg", "obtener_conexion_pg", "conectar_pg",
                "get_engine_qgis", "get_db_engine",
            ):
                fn = store.get(fn_name)
                if callable(fn):
                    try:
                        res = fn()
                        if hasattr(res, "connect"):
                            return res
                    except Exception:
                        pass

        try:
            for sec_key in ("postgres", "postgresql", "pg", "qgis", "supabase", "db"):
                pg_cfg = st.secrets.get(sec_key)
                if pg_cfg:
                    if "url" in pg_cfg and pg_cfg["url"]:
                        return _create_engine_lt(pg_cfg["url"], pool_pre_ping=True)
                    host = pg_cfg.get("host") or "ti.miaa.mx"
                    port = pg_cfg.get("port") or 5432
                    dbname = pg_cfg.get("dbname") or pg_cfg.get("database") or "qgis"
                    user = pg_cfg.get("user") or pg_cfg.get("username")
                    password = pg_cfg.get("password") or ""
                    if user:
                        return _create_engine_lt(
                            f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}",
                            pool_pre_ping=True,
                        )
        except Exception:
            pass

        pg_url_env = _os_lt.getenv("POSTGRES_URL") or _os_lt.getenv("DATABASE_URL")
        if pg_url_env:
            return _create_engine_lt(pg_url_env, pool_pre_ping=True)
        return None

    @st.cache_data(ttl=300, show_spinner=False)
    def cargar_lotes_pg():
        eng = _resolver_engine_pg_lotes()
        if eng is None:
            return gpd.GeoDataFrame(), "No se encontró engine de PostgreSQL para \"Usuarios\".\"Predios_MR60ZLINK\"."

        sql_exacto = (
            'SELECT id, geom, fid, "CVE_CAT_OR", "SHAPE_STAr", "NOM_ASEN", '
            '"TIPO", "NOMBRE_COM", "Sector", "Distrito", "Col_atl", "MR", '
            '"Sector_comercial", "Orden_inst" '
            'FROM "Usuarios"."Predios_MR60ZLINK"'
        )

        try:
            with eng.connect() as conn:
                df_raw = pd.read_sql(_text_lt(sql_exacto), conn)
            if df_raw is None or df_raw.empty:
                return gpd.GeoDataFrame(), "\"Usuarios\".\"Predios_MR60ZLINK\" devolvió 0 filas."

            gdf_out = gpd.GeoDataFrame(df_raw, geometry="geom")
            if gdf_out.geometry.dtype == object and not gdf_out.geometry.dropna().empty:
                first_val = gdf_out.geometry.dropna().iloc[0]
                if isinstance(first_val, (bytes, bytearray, memoryview)):
                    from shapely import wkb as _wkb_lt
                    gdf_out["geometry"] = [
                        _wkb_lt.loads(bytes(v)) if v is not None else None
                        for v in gdf_out["geometry"]
                    ]
                    gdf_out = gpd.GeoDataFrame(gdf_out, geometry="geometry")
                elif isinstance(first_val, str):
                    from shapely import wkt as _wkt_lt
                    gdf_out["geometry"] = [
                        _wkt_lt.loads(v) if v is not None else None
                        for v in gdf_out["geometry"]
                    ]
                    gdf_out = gpd.GeoDataFrame(gdf_out, geometry="geometry")
            return gdf_out, ""
        except Exception as exc:
            return gpd.GeoDataFrame(), str(exc)

    gdf_levantamientos_src = cargar_levantamientos_pg()
    gdf_lotes_src, err_lotes_msg = cargar_lotes_pg()
    if err_lotes_msg and (gdf_lotes_src is None or gdf_lotes_src.empty):
        st.caption(f"⚠️ Capa Lotes (\"Usuarios\".\"Predios_MR60ZLINK\"): {err_lotes_msg}")

    def _normalizar_predio_viv(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ""
        s = str(val).strip().upper()
        if s in ("", "NONE", "NAN", "NULL", "NAT"):
            return ""
        try:
            f_val = float(s)
            if f_val.is_integer():
                return str(int(f_val))
        except Exception:
            pass
        return s

    def _coord_valida(lat_v, lon_v):
        try:
            if lat_v is None or lon_v is None:
                return False
            la = float(lat_v)
            lo = float(lon_v)
            if not (np.isfinite(la) and np.isfinite(lo)):
                return False
            if la == 0.0 and lo == 0.0:
                return False
            if abs(la) <= 90.0 and abs(lo) <= 180.0:
                return True
            if abs(lo) <= 90.0 and abs(la) <= 180.0:
                return True
            if abs(la) > 180.0 or abs(lo) > 180.0:
                return True
            return False
        except Exception:
            return False

    @st.cache_data(show_spinner=False)
    def _obtener_predios_levantados_con_coord(firma_lev_p, _gdf_lev_in):
        validos = set()
        if _gdf_lev_in is None or getattr(_gdf_lev_in, "empty", True):
            return validos

        col_pv = next(
            (c for c in ["Predio_Viv", "predio_viv", "PREDIO_VIV"] if c in _gdf_lev_in.columns),
            None,
        )
        if not col_pv:
            return validos

        n_rows = len(_gdf_lev_in)
        mask_ok = np.zeros(n_rows, dtype=bool)

        for c_lat, c_lon in [("latitud", "longitud"), ("Latitud", "Longitud")]:
            if c_lat in _gdf_lev_in.columns and c_lon in _gdf_lev_in.columns:
                la_arr = pd.to_numeric(_gdf_lev_in[c_lat], errors="coerce").to_numpy(dtype=np.float64)
                lo_arr = pd.to_numeric(_gdf_lev_in[c_lon], errors="coerce").to_numpy(dtype=np.float64)
                m_xy = (
                    np.isfinite(la_arr)
                    & np.isfinite(lo_arr)
                    & ~((la_arr == 0.0) & (lo_arr == 0.0))
                    & (
                        ((np.abs(la_arr) <= 90.0) & (np.abs(lo_arr) <= 180.0))
                        | ((np.abs(lo_arr) <= 90.0) & (np.abs(la_arr) <= 180.0))
                        | ((np.abs(la_arr) > 180.0) | (np.abs(lo_arr) > 180.0))
                    )
                )
                mask_ok |= m_xy

        geom_col = None
        if isinstance(_gdf_lev_in, gpd.GeoDataFrame):
            if "geom" in _gdf_lev_in.columns:
                geom_col = "geom"
            elif _gdf_lev_in.geometry.name in _gdf_lev_in.columns:
                geom_col = _gdf_lev_in.geometry.name

        if geom_col is not None and not np.all(mask_ok):
            geoms_arr = _gdf_lev_in[geom_col].to_numpy()
            for i in np.flatnonzero(~mask_ok):
                g_val = geoms_arr[i]
                if g_val is not None and not getattr(g_val, "is_empty", True):
                    try:
                        pt_g = g_val.representative_point()
                        if _coord_valida(pt_g.y, pt_g.x):
                            mask_ok[i] = True
                    except Exception:
                        pass

        pv_series = _gdf_lev_in.loc[mask_ok, col_pv].dropna()
        for raw_v in pv_series.tolist():
            norm_v = _normalizar_predio_viv(raw_v)
            if norm_v:
                validos.add(norm_v)

        return validos

    def _formato_badge_conteo(n):
        n_int = int(n)
        if n_int >= 1000:
            val_k = round(n_int / 1000.0, 1)
            txt_k = f"{val_k:.1f}".rstrip("0").rstrip(".")
            return f"{txt_k}k"
        return f"{n_int:,}"

    def _extraer_fid_prop(props):
        if not isinstance(props, dict):
            return None
        raw_id = props.get("fid", props.get("id"))
        if raw_id is None or str(raw_id).strip() == "":
            return None
        s_id = str(raw_id).strip()
        try:
            return str(int(float(s_id)))
        except Exception:
            return s_id

    def _norm_sec_com(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ""
        s = str(val).strip().upper()
        if s in ("", "NONE", "NAN", "NULL", "N/D"):
            return ""
        try:
            if "_limpiar_sector" in globals() and callable(globals()["_limpiar_sector"]):
                s = str(globals()["_limpiar_sector"](s)).strip().upper()
        except Exception:
            pass
        return _re_lt.sub(r"\s+", " ", s)

    @st.cache_data(show_spinner=False)
    def _preparar_gdf_wgs84(firma_g, _gdf_in, geom_col_name="geom", filtrar_coord_validas=False):
        if _gdf_in is None or getattr(_gdf_in, "empty", True):
            return None
        if not isinstance(_gdf_in, gpd.GeoDataFrame):
            return None
        g_tmp = _gdf_in.copy()
        if geom_col_name in g_tmp.columns and g_tmp.geometry.name != geom_col_name:
            g_tmp = g_tmp.set_geometry(geom_col_name)
        g_tmp = g_tmp[g_tmp.geometry.notna() & (~g_tmp.geometry.is_empty)].copy()
        if g_tmp.empty:
            return None

        try:
            g_tmp["geometry"] = g_tmp.geometry.buffer(0)
            g_tmp = g_tmp[g_tmp.geometry.notna() & (~g_tmp.geometry.is_empty)].copy()
        except Exception:
            pass

        if g_tmp.empty:
            return None

        if g_tmp.crs is None:
            try:
                b0 = g_tmp.total_bounds
                if abs(float(b0[0])) > 180 or abs(float(b0[1])) > 90:
                    g_tmp = g_tmp.set_crs("EPSG:32613", allow_override=True).to_crs("EPSG:4326")
                else:
                    g_tmp = g_tmp.set_crs("EPSG:4326", allow_override=True)
            except Exception:
                g_tmp = g_tmp.set_crs("EPSG:4326", allow_override=True)
        elif str(g_tmp.crs) != "EPSG:4326":
            g_tmp = g_tmp.to_crs("EPSG:4326")

        if filtrar_coord_validas and not g_tmp.empty:
            pts_rep = g_tmp.geometry.representative_point()
            px = pts_rep.x.to_numpy(dtype=np.float64)
            py = pts_rep.y.to_numpy(dtype=np.float64)
            mask_valid = (
                np.isfinite(px)
                & np.isfinite(py)
                & ~((px == 0.0) & (py == 0.0))
                & (py >= -90.0)
                & (py <= 90.0)
                & (px >= -180.0)
                & (px <= 180.0)
            )
            g_tmp = g_tmp.iloc[mask_valid].copy()

        if g_tmp.empty:
            return None

        cols_drop = [
            c for c in g_tmp.columns
            if c != g_tmp.geometry.name and pd.api.types.is_datetime64_any_dtype(g_tmp[c])
        ]
        if cols_drop:
            g_tmp = g_tmp.drop(columns=cols_drop)
        return g_tmp

    @st.cache_data(show_spinner=False)
    def _precalcular_modo_dashboard(
        modo_p,
        firma_df,
        firma_metas,
        firma_mr,
        firma_col,
        firma_lev,
        firma_lotes,
        es_oscuro_flag,
        azul_texto_val,
        meta_tot_val,
        lat_c_val,
        lon_c_val,
        _df_filt,
        _df_metas_filt,
        _gdf_mr,
        _gdf_col,
        _gdf_lev,
        _gdf_lotes,
        _theme_snap,
    ):
        colores_pol_paleta = [
            "#22c55e", "#3b82f6", "#f59e0b", "#ec4899", "#8b5cf6",
            "#06b6d4", "#ef4444", "#84cc16", "#f97316", "#14b8a6",
            "#a855f7", "#eab308", "#10b981", "#6366f1", "#f43f5e",
            "#0ea5e9", "#d946ef", "#eab308", "#16a34a", "#2563eb",
        ]

        predios_levantados_set = _obtener_predios_levantados_con_coord(firma_lev, _gdf_lev)
        gdf_lev_wgs = _preparar_gdf_wgs84(
            firma_lev, _gdf_lev, geom_col_name="geom", filtrar_coord_validas=True
        )
        gdf_lotes_wgs = _preparar_gdf_wgs84(
            firma_lotes, _gdf_lotes, geom_col_name="geom", filtrar_coord_validas=True
        )

        gdf_mr_prep = None
        if _gdf_mr is not None and not _gdf_mr.empty:
            gdf_mr_prep = _gdf_mr.copy()
            gdf_mr_prep["_fid_key"] = [
                _extraer_fid_prop(row) or str(idx)
                for idx, row in gdf_mr_prep.iterrows()
            ]
            bounds_mr = gdf_mr_prep.total_bounds
            base_map_lon = float((bounds_mr[0] + bounds_mr[2]) / 2.0)
            base_map_lat = float((bounds_mr[1] + bounds_mr[3]) / 2.0)
        else:
            base_map_lon = float(lon_c_val)
            base_map_lat = float(lat_c_val)

        lev_por_pol = {}
        if gdf_mr_prep is not None and not gdf_mr_prep.empty and gdf_lev_wgs is not None and not gdf_lev_wgs.empty:
            gdf_lev_pts = gdf_lev_wgs.copy()
            gdf_lev_pts["geometry"] = gdf_lev_pts.geometry.representative_point()
            joined_lev = gpd.sjoin(
                gdf_lev_pts,
                gdf_mr_prep[["_fid_key", "geometry"]],
                how="inner",
                predicate="within",
            )
            if not joined_lev.empty:
                c_pv_l = next((c for c in ["Predio_Viv", "predio_viv", "PREDIO_VIV"] if c in gdf_lev_wgs.columns), None)
                c_sr_l = next((c for c in ["serie", "serieMedidor"] if c in gdf_lev_wgs.columns), None)
                for fk_l, grp_l in joined_lev.groupby("_fid_key"):
                    idx_u = grp_l.index.unique()
                    sub_l = gdf_lev_wgs.loc[idx_u]
                    pts_l = gdf_lev_pts.loc[idx_u].geometry
                    lats_l = pts_l.y.to_numpy(dtype=np.float64)
                    lons_l = pts_l.x.to_numpy(dtype=np.float64)
                    pv_arr = sub_l[c_pv_l].fillna("").astype(str).to_numpy() if c_pv_l else np.full(len(idx_u), "")
                    sr_arr = sub_l[c_sr_l].fillna("").astype(str).to_numpy() if c_sr_l else np.full(len(idx_u), "")
                    mid_arr = sub_l["medidorId"].fillna("").astype(str).to_numpy() if "medidorId" in sub_l.columns else np.full(len(idx_u), "")
                    usu_arr = sub_l["usuarioNombre"].fillna("").astype(str).to_numpy() if "usuarioNombre" in sub_l.columns else np.full(len(idx_u), "")
                    fec_arr = sub_l["fechaRegistro"].fillna("").astype(str).to_numpy() if "fechaRegistro" in sub_l.columns else np.full(len(idx_u), "")

                    lev_por_pol[str(fk_l)] = [
                        {
                            "lat": float(lats_l[k]),
                            "lon": float(lons_l[k]),
                            "predio": str(pv_arr[k]),
                            "serie": str(sr_arr[k]),
                            "medidor_id": str(mid_arr[k]),
                            "usuario": str(usu_arr[k]),
                            "fecha": str(fec_arr[k]),
                        }
                        for k in range(len(idx_u))
                    ]

        lotes_por_pol = {}
        if gdf_mr_prep is not None and not gdf_mr_prep.empty and gdf_lotes_wgs is not None and not gdf_lotes_wgs.empty:
            gdf_lotes_rep = gdf_lotes_wgs.copy()
            gdf_lotes_rep["geometry"] = gdf_lotes_rep.geometry.representative_point()
            pts_lt_all = gdf_lotes_rep.geometry
            lats_lt_all = pts_lt_all.y.to_numpy(dtype=np.float64)
            lons_lt_all = pts_lt_all.x.to_numpy(dtype=np.float64)

            n_lt = len(gdf_lotes_wgs)
            id_lt_arr = gdf_lotes_wgs["id"].fillna("").astype(str).to_numpy() if "id" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            fid_lt_arr = gdf_lotes_wgs["fid"].fillna("").astype(str).to_numpy() if "fid" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            cve_lt_arr = gdf_lotes_wgs["CVE_CAT_OR"].fillna("").astype(str).to_numpy() if "CVE_CAT_OR" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            nom_asen_arr = gdf_lotes_wgs["NOM_ASEN"].fillna("").astype(str).to_numpy() if "NOM_ASEN" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            tipo_lt_arr = gdf_lotes_wgs["TIPO"].fillna("").astype(str).to_numpy() if "TIPO" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            nom_com_arr = gdf_lotes_wgs["NOMBRE_COM"].fillna("").astype(str).to_numpy() if "NOMBRE_COM" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            sec_num_lt_arr = gdf_lotes_wgs["Sector"].fillna("").astype(str).to_numpy() if "Sector" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            dist_lt_arr = gdf_lotes_wgs["Distrito"].fillna("").astype(str).to_numpy() if "Distrito" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            col_lt_arr = gdf_lotes_wgs["Col_atl"].fillna("").astype(str).to_numpy() if "Col_atl" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            mr_lt_arr = gdf_lotes_wgs["MR"].fillna("").astype(str).to_numpy() if "MR" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            sec_lt_arr = (
                gdf_lotes_wgs["Sector_comercial"].fillna("").astype(str).map(_norm_sec_com).to_numpy()
                if "Sector_comercial" in gdf_lotes_wgs.columns
                else np.full(n_lt, "")
            )
            orden_lt_arr = gdf_lotes_wgs["Orden_inst"].fillna("").astype(str).to_numpy() if "Orden_inst" in gdf_lotes_wgs.columns else np.full(n_lt, "")

            def _item_lote(pos_i):
                return {
                    "lat": float(lats_lt_all[pos_i]),
                    "lon": float(lons_lt_all[pos_i]),
                    "id_lote": str(id_lt_arr[pos_i]),
                    "fid_lote": str(fid_lt_arr[pos_i]),
                    "cve_cat": str(cve_lt_arr[pos_i]),
                    "nom_asen": str(nom_asen_arr[pos_i]),
                    "tipo": str(tipo_lt_arr[pos_i]),
                    "nombre_com": str(nom_com_arr[pos_i]),
                    "sector": str(sec_num_lt_arr[pos_i]),
                    "distrito": str(dist_lt_arr[pos_i]),
                    "colonia": str(col_lt_arr[pos_i]),
                    "mr": str(mr_lt_arr[pos_i]),
                    "sector_com": str(sec_lt_arr[pos_i]),
                    "orden_inst": str(orden_lt_arr[pos_i]),
                }

            pos_by_sec = {}
            for pos_i, s_k in enumerate(sec_lt_arr):
                if s_k:
                    pos_by_sec.setdefault(s_k, []).append(pos_i)

            for _, r_p in gdf_mr_prep.iterrows():
                fk_p = str(r_p["_fid_key"])
                sec_p_norm = _norm_sec_com(r_p["Sector_comercial"]) if "Sector_comercial" in r_p.index else ""
                if sec_p_norm and sec_p_norm in pos_by_sec:
                    lotes_por_pol[fk_p] = [_item_lote(i_pos) for i_pos in pos_by_sec[sec_p_norm]]

            if len(lotes_por_pol) < len(gdf_mr_prep):
                try:
                    joined_lotes = gpd.sjoin(
                        gdf_lotes_rep,
                        gdf_mr_prep[["_fid_key", "geometry"]],
                        how="inner",
                        predicate="intersects",
                    )
                    if not joined_lotes.empty:
                        pos_lookup = {idx_val: pos_k for pos_k, idx_val in enumerate(gdf_lotes_rep.index)}
                        for fk_lt, grp_lt in joined_lotes.groupby("_fid_key"):
                            fk_s = str(fk_lt)
                            if fk_s not in lotes_por_pol or not lotes_por_pol[fk_s]:
                                pos_list = [
                                    pos_lookup[idx_val]
                                    for idx_val in grp_lt.index.unique()
                                    if idx_val in pos_lookup
                                ]
                                lotes_por_pol[fk_s] = [_item_lote(p_i) for p_i in pos_list]
                except Exception:
                    pass

        col_geojson_str = (
            _gdf_col.to_json()
            if _gdf_col is not None and not _gdf_col.empty
            else "null"
        )

        if _df_metas_filt is not None and not _df_metas_filt.empty:
            df_meta_base = _df_metas_filt.groupby(
                ["Colonia_ATL", "Poligono_de_instalacion"], as_index=False
            )["Usuarios_nueva_instalacion"].sum()
            df_meta_base["colonia_key"] = (
                df_meta_base["Colonia_ATL"].astype(str).str.strip().str.upper()
            )
        else:
            df_meta_base = pd.DataFrame(
                columns=["Colonia_ATL", "Poligono_de_instalacion", "Usuarios_nueva_instalacion", "colonia_key"]
            )

        if _df_filt is not None and not _df_filt.empty and "usuarioExterno" in _df_filt.columns:
            ext_mask_all = _df_filt["usuarioExterno"].to_numpy(dtype=bool)
            if modo_p == "Miaa":
                df_sub = _df_filt.iloc[~ext_mask_all]
            elif modo_p == "Externo":
                df_sub = _df_filt.iloc[ext_mask_all]
            else:
                df_sub = _df_filt
        else:
            df_sub = _df_filt if _df_filt is not None else pd.DataFrame()

        if not df_sub.empty and "usuarioExterno" in df_sub.columns:
            ext_m = df_sub["usuarioExterno"].to_numpy(dtype=bool)
            tot_ext = int(ext_m.sum())
            tot_miaa = int((~ext_m).sum())
        else:
            tot_ext = 0
            tot_miaa = 0

        tot_inst = len(df_sub)
        pct_av = round((tot_inst / meta_tot_val) * 100, 2) if meta_tot_val > 0 else 0.0
        sin_crd = (
            int(df_sub["latitud"].isna().sum())
            if not df_sub.empty and "latitud" in df_sub.columns
            else 0
        )
        tot_anom = (
            int((df_sub["anomalia_nombre"] != "SIN ANOMALÍA / REGULAR").sum())
            if not df_sub.empty and "anomalia_nombre" in df_sub.columns
            else 0
        )

        if not df_meta_base.empty:
            if not df_sub.empty and "colonia" in df_sub.columns:
                col_k = df_sub["colonia"].astype(str).str.strip().str.upper()
                conteo_c = (
                    col_k.value_counts()
                    .rename_axis("colonia_key")
                    .reset_index(name="Med_Instalados_API")
                )
            else:
                conteo_c = pd.DataFrame(columns=["colonia_key", "Med_Instalados_API"])

            df_ef = pd.merge(df_meta_base, conteo_c, on="colonia_key", how="left")
            df_ef["Med_Instalados_API"] = df_ef["Med_Instalados_API"].fillna(0).astype(int)
            denom_e = df_ef["Usuarios_nueva_instalacion"].to_numpy(dtype=float)
            numer_e = df_ef["Med_Instalados_API"].to_numpy(dtype=float)
            pct_e = np.where(denom_e > 0, (numer_e / denom_e) * 100.0, 0.0)
            df_ef["pct_sort"] = pct_e
            df_ef = df_ef.sort_values(by="pct_sort", ascending=False).reset_index(drop=True)
            df_ef["%"] = df_ef["pct_sort"].round(2).astype(str) + "%"
            df_ef = df_ef.rename(
                columns={
                    "Colonia_ATL": "Colonia",
                    "Usuarios_nueva_instalacion": "Med. a instalar",
                    "Med_Instalados_API": "Med. instalados",
                    "Poligono_de_instalacion": "Polígono",
                }
            )[["Colonia", "Med. a instalar", "Med. instalados", "%", "Polígono"]]
        else:
            df_ef = pd.DataFrame(
                columns=["Colonia", "Med. a instalar", "Med. instalados", "%", "Polígono"]
            )

        if not df_sub.empty and "latitud" in df_sub.columns and "longitud" in df_sub.columns:
            df_coords = df_sub.dropna(subset=["latitud", "longitud"]).copy()
        else:
            df_coords = df_sub.iloc[0:0].copy() if not df_sub.empty else pd.DataFrame()

        pts_por_pol = {}
        pol_js = []
        m_lat_v, m_lon_v = base_map_lat, base_map_lon

        if gdf_mr_prep is not None and not gdf_mr_prep.empty:
            if not df_coords.empty:
                gdf_pts = gpd.GeoDataFrame(
                    df_coords,
                    geometry=gpd.points_from_xy(
                        df_coords["longitud"].to_numpy(dtype=np.float64),
                        df_coords["latitud"].to_numpy(dtype=np.float64),
                    ),
                    crs="EPSG:4326",
                )
                joined = gpd.sjoin(
                    gdf_pts,
                    gdf_mr_prep[["_fid_key", "geometry"]],
                    how="inner",
                    predicate="within",
                )
                if not joined.empty:
                    fecha_s = (
                        pd.to_datetime(df_coords["fechaInstalacion"], errors="coerce")
                        .dt.strftime("%d/%m/%Y")
                        .fillna("")
                        if "fechaInstalacion" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    nom_s = (
                        df_coords["nombreCliente"].fillna("").astype(str)
                        if "nombreCliente" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_pred_inst = next(
                        (c for c in ["predio_viv", "Predio_Viv", "PREDIO_VIV"] if c in df_coords.columns),
                        None,
                    )
                    pred_s = (
                        df_coords[col_pred_inst].fillna("").astype(str)
                        if col_pred_inst
                        else pd.Series("", index=df_coords.index)
                    )
                    dom_s = (
                        df_coords["domicilio"].fillna("").astype(str)
                        if "domicilio" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_s = (
                        df_coords["colonia"].fillna("").astype(str)
                        if "colonia" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    niv_s = (
                        df_coords["nivel"].fillna("").astype(str)
                        if "nivel" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_ser = next(
                        (c for c in ["serieMedidor", "serie"] if c in df_coords.columns), None
                    )
                    ser_s = (
                        df_coords[col_ser].fillna("").astype(str)
                        if col_ser
                        else pd.Series("", index=df_coords.index)
                    )
                    lug_s = (
                        df_coords["tipo_instalacion_nombre"].fillna("").astype(str)
                        if "tipo_instalacion_nombre" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    ext_s = (
                        df_coords["usuarioExterno"].fillna(False).astype(bool)
                        if "usuarioExterno" in df_coords.columns
                        else pd.Series(False, index=df_coords.index)
                    )

                    color_miaa_hex = "#d400ff" if es_oscuro_flag else "#9333ea"
                    for fk, grp in joined.groupby("_fid_key"):
                        lista_pts = []
                        for idx_pt in grp.index.unique():
                            row_pt = df_coords.loc[idx_pt]
                            es_ext_v = bool(ext_s.loc[idx_pt])
                            pred_raw_v = str(pred_s.loc[idx_pt])
                            pred_norm_v = _normalizar_predio_viv(pred_raw_v)
                            lat_f = float(row_pt["latitud"])
                            lon_f = float(row_pt["longitud"])
                            coord_ok_pt = _coord_valida(lat_f, lon_f)
                            esta_levantado_v = (
                                coord_ok_pt
                                and pred_norm_v != ""
                                and pred_norm_v in predios_levantados_set
                            )
                            if not esta_levantado_v:
                                color_pt = "#ef4444"
                                estado_lev_txt = "NO LEVANTADO"
                            else:
                                color_pt = "#f59e0b" if es_ext_v else color_miaa_hex
                                estado_lev_txt = "Levantado"

                            lista_pts.append({
                                "lat": lat_f,
                                "lon": lon_f,
                                "ext": es_ext_v,
                                "levantado": esta_levantado_v,
                                "estado_lev": estado_lev_txt,
                                "color": color_pt,
                                "nombre": str(nom_s.loc[idx_pt]),
                                "predio": pred_raw_v,
                                "dom": str(dom_s.loc[idx_pt]),
                                "col": str(col_s.loc[idx_pt]),
                                "niv": str(niv_s.loc[idx_pt]),
                                "ser": str(ser_s.loc[idx_pt]),
                                "fec": str(fecha_s.loc[idx_pt]),
                                "lug": str(lug_s.loc[idx_pt]),
                            })
                        pts_por_pol[str(fk)] = lista_pts

            gdf_mr_c = gdf_mr_prep.copy()
            meta_por_fid = {}
            inst_por_fid = {}
            sector_por_fid = {}

            for _, r_p in gdf_mr_c.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(len(pts_por_pol.get(fk_p, [])))
                inst_por_fid[fk_p] = max(inst_por_fid.get(fk_p, 0), cant_p)

                val_med = r_p["Medidores"] if "Medidores" in r_p.index else 0
                try:
                    num_med = int(round(float(val_med))) if pd.notna(val_med) else 0
                except Exception:
                    num_med = 0
                meta_por_fid[fk_p] = max(meta_por_fid.get(fk_p, 0), num_med)

                sec_raw = r_p["Sector_comercial"] if "Sector_comercial" in r_p.index else None
                sector_por_fid[fk_p] = (
                    _limpiar_sector(sec_raw)
                    if pd.notna(sec_raw) and str(sec_raw).strip()
                    else "N/D"
                )

            sector_lista, inst_lista, db_lista, porc_lista, color_porc_lista = [], [], [], [], []
            for _, r_p in gdf_mr_c.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(len(pts_por_pol.get(fk_p, [])))
                meta_p = int(meta_por_fid.get(fk_p, 0))
                sec_p = sector_por_fid.get(fk_p, "N/D")
                pct_p = round((cant_p / meta_p) * 100.0, 1) if meta_p > 0 else 0.0

                sector_lista.append(sec_p)
                inst_lista.append(cant_p)
                db_lista.append(meta_p)
                porc_lista.append(pct_p)

                if pct_p >= 70.0:
                    color_porc_lista.append("#22a05b")
                elif pct_p >= 35.0:
                    color_porc_lista.append("#d69e2e")
                else:
                    color_porc_lista.append("#e5534b")

            gdf_mr_c["_sector_txt"] = sector_lista
            gdf_mr_c["_med_instalados"] = inst_lista
            gdf_mr_c["_med_db"] = db_lista
            gdf_mr_c["porc_instalacion"] = porc_lista
            gdf_mr_c["_color_porc"] = color_porc_lista
            gdf_geojson_str = gdf_mr_c.drop(columns=["_fid_key", "geom"], errors="ignore").to_json()

            for i_p, (_, r_p) in enumerate(gdf_mr_c.iterrows()):
                geom_p = r_p.geometry
                if geom_p is None or geom_p.is_empty:
                    continue
                fk_p = str(r_p["_fid_key"])
                pts_p = pts_por_pol.get(fk_p, [])
                lev_p = lev_por_pol.get(fk_p, [])
                lotes_p = lotes_por_pol.get(fk_p, [])
                cant_p = len(pts_p)
                if cant_p <= 0 and len(lev_p) <= 0 and len(lotes_p) <= 0:
                    continue
                pt_rep = geom_p.representative_point()
                pol_js.append({
                    "fid": fk_p,
                    "lat": float(pt_rep.y),
                    "lon": float(pt_rep.x),
                    "cant": cant_p,
                    "porc": float(r_p["porc_instalacion"]),
                    "badge": _formato_badge_conteo(cant_p),
                    "color": colores_pol_paleta[i_p % len(colores_pol_paleta)],
                    "puntos": pts_p,
                    "levantamientos": lev_p,
                    "lotes": lotes_p,
                })
        else:
            gdf_geojson_str = "null"
            if not df_coords.empty:
                m_lat_v = float(df_coords["latitud"].mean())
                m_lon_v = float(df_coords["longitud"].mean())

        api_key = "cb1_26ji_1_864817f3cb73c0bdbe0daccd"
        badge_bg = "#1e3a5f" if not es_oscuro_flag else "#0f2942"
        badge_border = "#ffffff" if not es_oscuro_flag else "#38bdf8"
        tile_osm = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        tile_dark = f"https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}.png?key={api_key}"
        tile_sat = "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}"
        tile_light = f"https://{{s}}.basemaps.cartocdn.com/rastertiles/light_all/{{z}}/{{x}}/{{y}}.png?key={api_key}"

        mapa_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body {{
                    margin: 0; padding: 0; width: 100%; height: 100%;
                    background: {_theme_snap["card_bg"]};
                }}
                #map {{
                    width: 100%; height: 100%;
                    background: {_theme_snap["card_bg"]};
                }}
                .leaflet-control-attribution {{ display: none !important; }}
                .pol-badge-circle {{
                    box-sizing: border-box;
                    background-color: {badge_bg};
                    color: #ffffff;
                    border: 2.5px solid {badge_border};
                    border-radius: 50%;
                    width: 38px;
                    height: 38px;
                    padding: 0;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-family: sans-serif;
                    font-size: 11px;
                    font-weight: 800;
                    box-shadow: 0 3px 8px rgba(0,0,0,0.35);
                    white-space: nowrap;
                    transform: translate(-50%, -50%);
                    cursor: pointer;
                    transition: transform 0.15s ease, border-color 0.15s ease;
                }}
                .pol-badge-circle:hover {{
                    transform: translate(-50%, -50%) scale(1.12);
                }}
                .pol-badge-active {{
                    border-color: #facc15 !important;
                    background-color: #0284c7 !important;
                    transform: translate(-50%, -50%) scale(1.15);
                }}
                .btn-fullscreen-map {{
                    position: absolute;
                    top: 10px;
                    right: 10px;
                    z-index: 100000;
                    width: 32px;
                    height: 32px;
                    background: {_theme_snap["card_bg"]};
                    color: {_theme_snap["text"]};
                    border: 1px solid {_theme_snap["border"]};
                    border-radius: 6px;
                    font-family: sans-serif;
                    font-size: 15px;
                    font-weight: 700;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                }}
                .left-actions-stack {{
                    position: absolute;
                    bottom: 10px;
                    left: 10px;
                    z-index: 100000;
                    display: flex;
                    flex-direction: column;
                    gap: 6px;
                }}
                .btn-map-action {{
                    background: {_theme_snap["card_bg"]};
                    color: {_theme_snap["text"]};
                    border: 1px solid {_theme_snap["border"]};
                    border-radius: 6px;
                    padding: 5px 10px;
                    font-family: sans-serif;
                    font-size: 11px;
                    font-weight: 700;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                    text-align: left;
                }}
                .btn-map-action:hover {{
                    filter: brightness(0.95);
                }}
                #btnResetPts {{
                    display: none;
                }}
                .leaflet-popup-content-wrapper, .leaflet-popup-tip {{
                    background-color: {_theme_snap["popup_bg"]} !important;
                    color: {_theme_snap["popup_text"]} !important;
                    border: 1px solid {_theme_snap["popup_border"]} !important;
                }}
                .pol-popup-grid {{
                    font-size: 11px;
                    line-height: 1.38;
                    color: {_theme_snap["popup_text"]};
                    min-width: 215px;
                    max-height: 240px;
                    overflow-y: auto;
                }}
                .pol-popup-title {{
                    font-size: 12px;
                    font-weight: 700;
                    margin-bottom: 5px;
                    padding-bottom: 3px;
                    border-bottom: 1px solid {_theme_snap["popup_border"]};
                }}
                .pol-popup-row {{
                    display: flex;
                    justify-content: space-between;
                    gap: 10px;
                    padding: 1.5px 0;
                }}
                .pol-popup-k {{
                    font-weight: 600;
                    opacity: 0.85;
                }}
                .pol-popup-v {{
                    font-weight: 700;
                    text-align: right;
                }}
            </style>
        </head>
        <body>
            <div id="map"></div>
            <button id="btnFsMap" class="btn-fullscreen-map" title="Pantalla completa" onclick="toggleFullscreenMap()">⛶</button>
            <div class="left-actions-stack">
                <button id="btnShowAllPts" class="btn-map-action" onclick="mostrarTodosPuntos()">
                    Mostrar todos
                </button>
                <button id="btnResetPts" class="btn-map-action" onclick="togglePoligono(null, null, false)">
                    ✖ Ocultar puntos
                </button>
            </div>
            <script>
                const canvasRenderer = L.canvas({{ padding: 0.5 }});
                const map = L.map('map', {{ renderer: canvasRenderer }}).setView([{m_lat_v}, {m_lon_v}], 12);

                const baseOsm = L.tileLayer('{tile_osm}', {{ maxZoom: 19 }});
                const baseDark = L.tileLayer('{tile_dark}', {{ subdomains: 'abcd', maxZoom: 20 }});
                const baseSat = L.tileLayer('{tile_sat}', {{ maxZoom: 20 }});
                const baseLight = L.tileLayer('{tile_light}', {{ subdomains: 'abcd', maxZoom: 20 }});

                ({ "false" if es_oscuro_flag else "true" }) ? baseOsm.addTo(map) : baseDark.addTo(map);

                let isFsFallback = false;
                let savedIframeStyle = null;

                function findOwnIframe() {{
                    try {{
                        const iframes = window.parent.document.querySelectorAll('iframe');
                        for (const ifr of iframes) {{
                            if (ifr.contentWindow === window) return ifr;
                        }}
                    }} catch (e) {{}}
                    return null;
                }}

                function applyFallbackExpand(expand) {{
                    const ifr = findOwnIframe();
                    if (!ifr) return;
                    if (expand) {{
                        if (!savedIframeStyle) {{
                            savedIframeStyle = {{
                                position: ifr.style.position,
                                top: ifr.style.top,
                                left: ifr.style.left,
                                width: ifr.style.width,
                                height: ifr.style.height,
                                zIndex: ifr.style.zIndex,
                                background: ifr.style.background
                            }};
                        }}
                        ifr.style.position = 'fixed';
                        ifr.style.top = '0px';
                        ifr.style.left = '0px';
                        ifr.style.width = '100vw';
                        ifr.style.height = '100vh';
                        ifr.style.zIndex = '999999';
                        ifr.style.background = '{_theme_snap["card_bg"]}';
                    }} else if (savedIframeStyle) {{
                        ifr.style.position = savedIframeStyle.position;
                        ifr.style.top = savedIframeStyle.top;
                        ifr.style.left = savedIframeStyle.left;
                        ifr.style.width = savedIframeStyle.width;
                        ifr.style.height = savedIframeStyle.height;
                        ifr.style.zIndex = savedIframeStyle.zIndex;
                        ifr.style.background = savedIframeStyle.background;
                    }}
                    setTimeout(function() {{ map.invalidateSize(); }}, 120);
                }}

                function toggleFullscreenMap() {{
                    const ifr = findOwnIframe();
                    const targetEl = ifr || document.documentElement;
                    const fsDoc = (ifr && ifr.ownerDocument) ? ifr.ownerDocument : document;
                    const currentFs = fsDoc.fullscreenElement || fsDoc.webkitFullscreenElement || document.fullscreenElement || document.webkitFullscreenElement;

                    if (!currentFs && !isFsFallback) {{
                        const req = targetEl.requestFullscreen || targetEl.webkitRequestFullscreen || document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
                        if (req) {{
                            Promise.resolve(req.call(targetEl)).catch(function() {{
                                isFsFallback = true;
                                applyFallbackExpand(true);
                            }});
                        }} else {{
                            isFsFallback = true;
                            applyFallbackExpand(true);
                        }}
                        document.getElementById('btnFsMap').innerHTML = '✕';
                    }} else {{
                        const exitReq = fsDoc.exitFullscreen || fsDoc.webkitExitFullscreen || document.exitFullscreen || document.webkitExitFullscreen;
                        if (currentFs && exitReq) {{
                            Promise.resolve(exitReq.call(fsDoc)).catch(function() {{}});
                        }}
                        isFsFallback = false;
                        applyFallbackExpand(false);
                        document.getElementById('btnFsMap').innerHTML = '⛶';
                    }}
                    setTimeout(function() {{ map.invalidateSize(); }}, 150);
                }}

                document.addEventListener('fullscreenchange', function() {{
                    const active = !!(document.fullscreenElement || isFsFallback);
                    document.getElementById('btnFsMap').innerHTML = active ? '✕' : '⛶';
                    setTimeout(function() {{ map.invalidateSize(); }}, 120);
                }});

                const polGeojson = {gdf_geojson_str};
                const colGeojson = {col_geojson_str};
                const poligonosData = {_json.dumps(pol_js)};

                const polLayerMap = {{}};
                const polPopupMap = {{}};
                const ptsExtLayerMap = {{}};
                const ptsMiaaLayerMap = {{}};
                const ptsLevLayerMap = {{}};
                const lotesLayerMap = {{}};
                const badgeElMap = {{}};
                let activoFid = null;

                const fgPolMr = L.layerGroup().addTo(map);
                const fgPorcInst = L.layerGroup();
                const fgColonias = L.layerGroup();
                const fgBadges = L.layerGroup().addTo(map);
                const fgExtActivo = L.layerGroup().addTo(map);
                const fgMiaaActivo = L.layerGroup().addTo(map);
                const fgLevActivo = L.layerGroup();
                const fgLotesActivo = L.layerGroup().addTo(map);

                if (colGeojson) {{
                    L.geoJSON(colGeojson, {{
                        renderer: canvasRenderer,
                        style: {{ color: '{azul_texto_val}', weight: 1.1, fillOpacity: 0.05 }}
                    }}).addTo(fgColonias);
                }}

                function extraerFid(props) {{
                    if (!props) return null;
                    const raw = props.fid !== undefined && props.fid !== null ? props.fid : props.id;
                    if (raw === undefined || raw === null || String(raw).trim() === '') return null;
                    const num = Number(raw);
                    return !isNaN(num) && String(raw).trim() !== '' ? String(Math.trunc(num)) : String(raw).trim();
                }}

                function pickCampo(props, candidates) {{
                    if (!props) return 'N/D';
                    for (const k of candidates) {{
                        if (props[k] !== undefined && props[k] !== null && String(props[k]).trim() !== '') {{
                            return String(props[k]);
                        }}
                    }}
                    return 'N/D';
                }}

                function filaPopup(etiqueta, valor) {{
                    return `<div class="pol-popup-row"><span class="pol-popup-k">${{etiqueta}}:</span><span class="pol-popup-v">${{valor}}</span></div>`;
                }}

                function buildPoligonoPopupHtml(props, fk, tituloCabecera) {{
                    const p = props || {{}};
                    const idVal = pickCampo(p, ['id']);
                    const fidVal = fk || pickCampo(p, ['fid']);
                    const cvegeoVal = pickCampo(p, ['CVEGEO', 'cvegeo']);
                    const cpVal = pickCampo(p, ['CP', 'cp']);
                    const fechaActVal = pickCampo(p, ['FECHA_ACT', 'fecha_act']);
                    const nomAsenVal = pickCampo(p, ['NOM_ASEN', 'nom_asen']);
                    const tipoVal = pickCampo(p, ['TIPO', 'tipo']);
                    const nombreComVal = pickCampo(p, ['NOMBRE_COM', 'nombre_com']);
                    const sectorVal = pickCampo(p, ['Sector', 'sector']);
                    const distritoVal = pickCampo(p, ['Distrito', 'distrito']);
                    const colAtlVal = pickCampo(p, ['Col_atl', 'col_atl', 'Colonia_ATL']);
                    const usuarioVal = pickCampo(p, ['USUARIO', 'usuario']);
                    const pobtotVal = pickCampo(p, ['POBTOT', 'pobtot']);
                    const vivtotVal = pickCampo(p, ['VIVTOT', 'vivtot']);
                    const vivtot2Val = pickCampo(p, ['VIVTOT_2', 'vivtot_2']);
                    const mrVal = pickCampo(p, ['MR', 'mr']);
                    const secComVal = pickCampo(p, ['Sector_comercial', 'sector_comercial', '_sector_txt']);
                    const ordenInstVal = pickCampo(p, ['Orden_inst', 'orden_inst']);
                    const medidoresVal = pickCampo(p, ['Medidores', 'medidores', '_med_db']);
                    const areaKm2Val = pickCampo(p, ['area_km2', 'AREA_KM2']);
                    const verticeVal = pickCampo(p, ['vertice', 'VERTEX']);
                    const instApiVal = p._med_instalados !== undefined ? p._med_instalados : 0;
                    const pctVal = p.porc_instalacion !== undefined ? p.porc_instalacion : 0;

                    return (
                        `<div class="pol-popup-grid">` +
                        `<div class="pol-popup-title">${{tituloCabecera}} (FID: ${{fidVal}})</div>` +
                        filaPopup('id', idVal) +
                        filaPopup('fid', fidVal) +
                        filaPopup('CVEGEO', cvegeoVal) +
                        filaPopup('CP', cpVal) +
                        filaPopup('FECHA_ACT', fechaActVal) +
                        filaPopup('NOM_ASEN', nomAsenVal) +
                        filaPopup('TIPO', tipoVal) +
                        filaPopup('NOMBRE_COM', nombreComVal) +
                        filaPopup('Sector', sectorVal) +
                        filaPopup('Distrito', distritoVal) +
                        filaPopup('Col_atl', colAtlVal) +
                        filaPopup('USUARIO', usuarioVal) +
                        filaPopup('POBTOT', pobtotVal) +
                        filaPopup('VIVTOT', vivtotVal) +
                        filaPopup('VIVTOT_2', vivtot2Val) +
                        filaPopup('MR', mrVal) +
                        filaPopup('Sector_comercial', secComVal) +
                        filaPopup('Orden_inst', ordenInstVal) +
                        filaPopup('Medidores', medidoresVal) +
                        filaPopup('area_km2', areaKm2Val) +
                        filaPopup('vertice', verticeVal) +
                        filaPopup('Instalados (API)', instApiVal) +
                        filaPopup('Avance', `${{pctVal}}%`) +
                        `</div>`
                    );
                }}

                if (polGeojson) {{
                    L.geoJSON(polGeojson, {{
                        renderer: canvasRenderer,
                        style: function(feat) {{
                            const idx = (feat.id !== undefined) ? Number(feat.id) : 0;
                            const colores = ["#22c55e", "#3b82f6", "#f59e0b", "#ec4899", "#8b5cf6", "#06b6d4", "#ef4444", "#84cc16", "#f97316", "#14b8a6"];
                            const col = colores[Math.abs(idx) % colores.length];
                            return {{
                                fillColor: col,
                                color: '{_theme_snap["pol_line"]}',
                                weight: 1.6,
                                fillOpacity: 0.24
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const fk = extraerFid(feat.properties);
                            const popHtml = buildPoligonoPopupHtml(feat.properties, fk, 'Polígono Instalación MR');
                            if (fk) {{
                                polLayerMap[fk] = layer;
                                polPopupMap[fk] = popHtml;
                            }}
                            layer.bindPopup(popHtml, {{ maxWidth: 310 }});
                            layer.on('click', function(e) {{
                                L.DomEvent.stopPropagation(e);
                                if (fk) togglePoligono(fk, e.latlng, false);
                            }});
                        }}
                    }}).addTo(fgPolMr);

                    L.geoJSON(polGeojson, {{
                        renderer: canvasRenderer,
                        style: function(feat) {{
                            const p = feat.properties || {{}};
                            return {{
                                fillColor: p._color_porc || '#e5534b',
                                color: '#1d4ed8',
                                weight: 1.8,
                                fillOpacity: 0.82
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const fk = extraerFid(feat.properties);
                            const popHtml = buildPoligonoPopupHtml(feat.properties, fk, 'Polígono Instalado');
                            layer.bindPopup(popHtml, {{ maxWidth: 310 }});
                            layer.on('click', function(e) {{
                                L.DomEvent.stopPropagation(e);
                                if (fk) togglePoligono(fk, e.latlng, true);
                            }});
                        }}
                    }}).addTo(fgPorcInst);
                }}

                poligonosData.forEach(function(p) {{
                    const grpExt = L.layerGroup();
                    const grpMiaa = L.layerGroup();
                    const grpLev = L.layerGroup();
                    const grpLotes = L.layerGroup();

                    (p.puntos || []).forEach(function(pt) {{
                        const colorEstado = pt.levantado ? '#16a34a' : '#ef4444';
                        const popupHtml =
                            `<div style="font-size:11px;line-height:1.4;color:{_theme_snap["popup_text"]};">` +
                            `<b>Información del Servicio</b><br>` +
                            `<b>Levantamiento:</b> <span style="color:${{colorEstado}};font-weight:700;">${{pt.estado_lev}}</span><br>` +
                            `<b>Nombre:</b> ${{pt.nombre}}<br>` +
                            `<b>Número de Predio:</b> ${{pt.predio}}<br>` +
                            `<b>Domicilio:</b> ${{pt.dom}}<br>` +
                            `<b>Colonia:</b> ${{pt.col}}<br>` +
                            `<b>Nivel:</b> ${{pt.niv}}<br>` +
                            `<b>Serie del Medidor:</b> ${{pt.ser}}<br>` +
                            `<b>Fecha de Instalación:</b> ${{pt.fec}}<br>` +
                            `<b>Lugar de Instalación:</b> ${{pt.lug}}` +
                            `</div>`;
                        const cm = L.circleMarker([pt.lat, pt.lon], {{
                            renderer: canvasRenderer,
                            radius: pt.levantado ? 3.5 : 4.5,
                            color: pt.color,
                            fillColor: pt.color,
                            fillOpacity: 0.92,
                            weight: pt.levantado ? 1 : 1.5
                        }}).bindPopup(popupHtml, {{ maxWidth: 280 }});
                        if (pt.ext) cm.addTo(grpExt);
                        else cm.addTo(grpMiaa);
                    }});

                    (p.levantamientos || []).forEach(function(lv) {{
                        const predV = lv.predio || 'N/D';
                        const serV = lv.serie || 'N/D';
                        const medIdV = lv.medidor_id || 'N/D';
                        const usuV = lv.usuario || 'N/D';
                        const fecV = lv.fecha || 'N/D';
                        const popLev =
                            `<div class="pol-popup-grid">` +
                            `<div class="pol-popup-title">Levantamiento (Predio_Viv: ${{predV}})</div>` +
                            filaPopup('Predio_Viv', predV) +
                            filaPopup('Serie', serV) +
                            filaPopup('medidorId', medIdV) +
                            filaPopup('Usuario', usuV) +
                            filaPopup('Fecha', fecV) +
                            `</div>`;
                        const cmLev = L.circleMarker([lv.lat, lv.lon], {{
                            renderer: canvasRenderer,
                            radius: 4,
                            color: '#059669',
                            fillColor: '#10b981',
                            fillOpacity: 0.92,
                            weight: 1.3
                        }}).bindPopup(popLev, {{ maxWidth: 290 }});
                        cmLev.addTo(grpLev);
                    }});

                    (p.lotes || []).forEach(function(lt) {{
                        const idLt = lt.id_lote || 'N/D';
                        const fidLt = lt.fid_lote || 'N/D';
                        const cveLt = lt.cve_cat || 'N/D';
                        const nomAsenLt = lt.nom_asen || 'N/D';
                        const tipoLt = lt.tipo || 'N/D';
                        const nomComLt = lt.nombre_com || 'N/D';
                        const secLt = lt.sector || 'N/D';
                        const distLt = lt.distrito || 'N/D';
                        const colLt = lt.colonia || 'N/D';
                        const mrLt = lt.mr || 'N/D';
                        const secComLt = lt.sector_com || 'N/D';
                        const ordenLt = lt.orden_inst || 'N/D';
                        const popLt =
                            `<div class="pol-popup-grid">` +
                            `<div class="pol-popup-title">Lote (Sector_comercial: ${{secComLt}})</div>` +
                            filaPopup('id', idLt) +
                            filaPopup('fid', fidLt) +
                            filaPopup('CVE_CAT_OR', cveLt) +
                            filaPopup('NOM_ASEN', nomAsenLt) +
                            filaPopup('TIPO', tipoLt) +
                            filaPopup('NOMBRE_COM', nomComLt) +
                            filaPopup('Sector', secLt) +
                            filaPopup('Distrito', distLt) +
                            filaPopup('Col_atl', colLt) +
                            filaPopup('MR', mrLt) +
                            filaPopup('Sector_comercial', secComLt) +
                            filaPopup('Orden_inst', ordenLt) +
                            `</div>`;
                        const cmLt = L.circleMarker([lt.lat, lt.lon], {{
                            renderer: canvasRenderer,
                            radius: 5,
                            color: '#0369a1',
                            fillColor: '#00e5ff',
                            fillOpacity: 0.96,
                            weight: 1.6
                        }}).bindPopup(popLt, {{ maxWidth: 290 }});
                        cmLt.addTo(grpLotes);
                    }});

                    ptsExtLayerMap[p.fid] = grpExt;
                    ptsMiaaLayerMap[p.fid] = grpMiaa;
                    ptsLevLayerMap[p.fid] = grpLev;
                    lotesLayerMap[p.fid] = grpLotes;

                    const icon = L.divIcon({{
                        className: '',
                        html: `<div id="badge_${{p.fid}}" class="pol-badge-circle">${{p.badge}}</div>`,
                        iconSize: [0, 0],
                        iconAnchor: [0, 0]
                    }});

                    const mk = L.marker([p.lat, p.lon], {{ icon: icon, zIndexOffset: 500 }}).addTo(fgBadges);
                    mk.on('click', function(e) {{
                        L.DomEvent.stopPropagation(e);
                        togglePoligono(p.fid, null, false);
                    }});
                }});

                setTimeout(function() {{
                    poligonosData.forEach(function(p) {{
                        const el = document.getElementById('badge_' + p.fid);
                        if (el) badgeElMap[p.fid] = el;
                    }});
                }}, 50);

                function renderPuntosActivos(fid) {{
                    fgExtActivo.clearLayers();
                    fgMiaaActivo.clearLayers();
                    fgLevActivo.clearLayers();
                    fgLotesActivo.clearLayers();
                    if (!fid) return;
                    if (ptsExtLayerMap[fid]) {{
                        ptsExtLayerMap[fid].eachLayer(function(l) {{ fgExtActivo.addLayer(l); }});
                    }}
                    if (ptsMiaaLayerMap[fid]) {{
                        ptsMiaaLayerMap[fid].eachLayer(function(l) {{ fgMiaaActivo.addLayer(l); }});
                    }}
                    if (ptsLevLayerMap[fid]) {{
                        ptsLevLayerMap[fid].eachLayer(function(l) {{ fgLevActivo.addLayer(l); }});
                    }}
                    if (lotesLayerMap[fid]) {{
                        lotesLayerMap[fid].eachLayer(function(l) {{ fgLotesActivo.addLayer(l); }});
                    }}
                }}

                function mostrarTodosPuntos() {{
                    if (activoFid) {{
                        if (badgeElMap[activoFid]) badgeElMap[activoFid].classList.remove('pol-badge-active');
                        if (polLayerMap[activoFid]) polLayerMap[activoFid].setStyle({{ weight: 1.6, fillOpacity: 0.24 }});
                        activoFid = null;
                    }}
                    fgExtActivo.clearLayers();
                    fgMiaaActivo.clearLayers();
                    fgLevActivo.clearLayers();
                    fgLotesActivo.clearLayers();
                    poligonosData.forEach(function(p) {{
                        if (ptsExtLayerMap[p.fid]) {{
                            ptsExtLayerMap[p.fid].eachLayer(function(l) {{ fgExtActivo.addLayer(l); }});
                        }}
                        if (ptsMiaaLayerMap[p.fid]) {{
                            ptsMiaaLayerMap[p.fid].eachLayer(function(l) {{ fgMiaaActivo.addLayer(l); }});
                        }}
                        if (ptsLevLayerMap[p.fid]) {{
                            ptsLevLayerMap[p.fid].eachLayer(function(l) {{ fgLevActivo.addLayer(l); }});
                        }}
                    }});
                    document.getElementById('btnResetPts').style.display = 'block';
                }}

                function togglePoligono(fid, latlngPos, openPopupManual) {{
                    if (activoFid) {{
                        if (badgeElMap[activoFid]) badgeElMap[activoFid].classList.remove('pol-badge-active');
                        if (polLayerMap[activoFid]) {{
                            polLayerMap[activoFid].setStyle({{ weight: 1.6, fillOpacity: 0.24 }});
                            polLayerMap[activoFid].closePopup();
                        }}
                    }}

                    if (!fid || activoFid === fid) {{
                        activoFid = null;
                        renderPuntosActivos(null);
                        map.closePopup();
                        document.getElementById('btnResetPts').style.display = 'none';
                        return;
                    }}

                    activoFid = fid;
                    renderPuntosActivos(fid);
                    if (badgeElMap[fid]) badgeElMap[fid].classList.add('pol-badge-active');
                    if (polLayerMap[fid]) {{
                        polLayerMap[fid].setStyle({{ weight: 3, fillOpacity: 0.42 }});
                        if (polPopupMap[fid] && latlngPos) {{
                            if (openPopupManual) {{
                                L.popup({{ maxWidth: 310 }})
                                    .setLatLng(latlngPos)
                                    .setContent(polPopupMap[fid])
                                    .openOn(map);
                            }} else {{
                                polLayerMap[fid].openPopup(latlngPos);
                            }}
                        }}
                    }}
                    document.getElementById('btnResetPts').style.display = 'block';
                }}

                L.control.layers(
                    {{
                        "OpenStreetMap": baseOsm,
                        "Modo Oscuro (CARTO)": baseDark,
                        "Satélite con Calles": baseSat,
                        "Vista Clara": baseLight
                    }},
                    {{
                        "Polígonos Instalación MR": fgPolMr,
                        "Porcentaje de Instalación": fgPorcInst,
                        "Polígonos de Colonias": fgColonias,
                        "Levantamientos": fgLevActivo,
                        "Lotes": fgLotesActivo,
                        "Conteo por Polígono": fgBadges,
                        "Instalaciones Externo": fgExtActivo,
                        "Instalaciones MIAA": fgMiaaActivo
                    }},
                    {{ position: 'topleft' }}
                ).addTo(map);
            </script>
        </body>
        </html>
        """

        if not df_sub.empty and "tipo_instalacion_nombre" in df_sub.columns:
            df_t_cnt = df_sub["tipo_instalacion_nombre"].value_counts()
            tipo_labels = df_t_cnt.index.tolist()
            tipo_vals = df_t_cnt.values.tolist()

            up_t = df_sub["tipo_instalacion_nombre"].astype(str).str.upper()
            cnt_cuad = int(up_t.str.contains("CUADRO", na=False).sum())
            cnt_reg = int(up_t.str.contains("REGISTRO", na=False).sum())
        else:
            tipo_labels, tipo_vals = ["Sin Datos"], [0]
            cnt_cuad, cnt_reg = 0, 0

        if not df_sub.empty and "fecha_dt" in df_sub.columns and not df_sub["fecha_dt"].isna().all():
            per_s = df_sub["fecha_dt"].dropna().dt.to_period("M").value_counts().sort_index()
            meses_es_m = {
                1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
                5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
                9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
            }
            mes_labels = [f"{meses_es_m[p.month]} {p.year}" for p in per_s.index]
            mes_vals = per_s.values.tolist()
        else:
            mes_labels, mes_vals = ["Sin datos"], [0]

        return {
            "tot_inst": tot_inst,
            "tot_ext": tot_ext,
            "tot_miaa": tot_miaa,
            "pct_av": pct_av,
            "sin_crd": sin_crd,
            "tot_anom": tot_anom,
            "df_ef": df_ef,
            "mapa_html": mapa_html,
            "tipo_labels": tipo_labels,
            "tipo_vals": tipo_vals,
            "cnt_cuad": cnt_cuad,
            "cnt_reg": cnt_reg,
            "mes_labels": mes_labels,
            "mes_vals": mes_vals,
        }

    def _hash_df_ligero(df_obj):
        if df_obj is None or getattr(df_obj, "empty", True):
            return "empty"
        idx_part = str(len(df_obj))
        try:
            h_val = pd.util.hash_pandas_object(df_obj.index, index=False).sum()
            return f"{idx_part}_{h_val}"
        except Exception:
            return f"{idx_part}_{id(df_obj)}"

    firma_df_str = _hash_df_ligero(df_filtrado)
    firma_metas_str = _hash_df_ligero(df_metas_filtrado)
    firma_mr_str = _hash_df_ligero(gdf_poligonos_mr)
    firma_col_str = _hash_df_ligero(gdf_colonias)
    firma_lev_str = _hash_df_ligero(gdf_levantamientos_src)
    firma_lotes_str = _hash_df_ligero(gdf_lotes_src)

    theme_snapshot = {
        "card_bg": THEME["card_bg"],
        "text": THEME["text"],
        "border": THEME["border"],
        "popup_bg": THEME["popup_bg"],
        "popup_text": THEME["popup_text"],
        "popup_border": THEME["popup_border"],
        "pol_line": THEME["pol_line"],
    }

    def _pintar_dashboard_unico(modo_sel):
        est = _precalcular_modo_dashboard(
            modo_sel,
            firma_df_str,
            firma_metas_str,
            firma_mr_str,
            firma_col_str,
            firma_lev_str,
            firma_lotes_str,
            ES_OSCURO,
            AZUL_TEXTO,
            meta_total,
            lat_centro,
            lon_centro,
            df_filtrado,
            df_metas_filtrado,
            gdf_poligonos_mr,
            gdf_colonias,
            gdf_levantamientos_src,
            gdf_lotes_src,
            theme_snapshot,
        )

        if modo_sel == "Miaa":
            df_vista_prin = (
                df_filtrado.iloc[~df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
                if not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns
                else df_filtrado
            )
        elif modo_sel == "Externo":
            df_vista_prin = (
                df_filtrado.iloc[df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
                if not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns
                else df_filtrado
            )
        else:
            df_vista_prin = df_filtrado

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        with k1:
            st.markdown(
                render_metric_card("Meta Total", f"{meta_total:,}", "fa-solid fa-bullseye", "#0284c7"),
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                render_metric_card("Instalados", f"{est['tot_inst']:,}", "fa-solid fa-circle-check", "#16a34a"),
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                render_metric_card("Instalados Externo", f"{est['tot_ext']:,}", "fa-solid fa-hard-hat", "#d97706"),
                unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                render_metric_card("Instalados MIAA", f"{est['tot_miaa']:,}", "fa-solid fa-building-user", "#9333ea"),
                unsafe_allow_html=True,
            )
        with k5:
            st.markdown(
                render_metric_card("% Avance", f"{est['pct_av']}%", "fa-solid fa-chart-pie", "#e11d48"),
                unsafe_allow_html=True,
            )
        with k6:
            st.markdown(
                render_metric_card("Sin Coordenadas", f"{est['sin_crd']:,}", "fa-solid fa-triangle-exclamation", "#64748b"),
                unsafe_allow_html=True,
            )

        st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)

        col_mapa_izq, col_grid_der = st.columns([1.5, 1.5], gap="medium")

        with col_mapa_izq:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Mapa de Instalaciones (Externo vs MIAA)</p>",
                    unsafe_allow_html=True,
                )
                _components_html(est["mapa_html"], height=540, scrolling=False)

        with col_grid_der:
            fila_sup_1, fila_sup_2 = st.columns([1.15, 0.85], gap="medium")

            with fila_sup_1:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title'>Distribución por Tipo de Instalación</p>",
                        unsafe_allow_html=True,
                    )
                    colores_pie = [AZUL_TEXTO, "#22c55e", "#f59e0b", "#d400ff", "#f43f5e", "#94a3b8"]
                    fig_pie = go.Figure(
                        go.Pie(
                            labels=est["tipo_labels"],
                            values=est["tipo_vals"],
                            hole=0.5,
                            domain=dict(x=[0.0, 0.62], y=[0.04, 0.96]),
                            textinfo="value+percent",
                            texttemplate="%{value} (%{percent})",
                            textposition="outside",
                            textfont=dict(color=THEME["plotly_font"], size=8.5),
                            marker=dict(colors=colores_pie),
                            hovertemplate=(
                                "<b>%{label}</b><br>Cantidad: %{value:,}<br>Porcentaje: %{percent}<extra></extra>"
                            ),
                        )
                    )
                    aplicar_estilo_plotly(
                        fig_pie,
                        margin=dict(t=14, b=14, l=8, r=125),
                        height=215,
                        showlegend=True,
                        legend=dict(
                            orientation="v",
                            yanchor="middle",
                            y=0.5,
                            xanchor="left",
                            x=1.02,
                            font=dict(size=8.5, color=THEME["plotly_font"]),
                        ),
                    )
                    st.plotly_chart(
                        fig_pie,
                        use_container_width=True,
                        key=f"dash_prin_tipo_inst_pie_{modo_sel}_{THEME['modo']}",
                    )

            with fila_sup_2:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title'>Cuadro vs Registro</p>",
                        unsafe_allow_html=True,
                    )
                    cnt_cuadro = est["cnt_cuad"]
                    cnt_reg = est["cnt_reg"]
                    tot_cr = cnt_cuadro + cnt_reg

                    if tot_cr > 0:
                        txt_centro = (
                            f"{tot_cr/1000:.1f} mil".replace(".", ",")
                            if tot_cr >= 1000
                            else f"{tot_cr:,}"
                        )
                        fig_cr = go.Figure(
                            go.Pie(
                                labels=["CUADRO", "REGISTRO"],
                                values=[cnt_cuadro, cnt_reg],
                                hole=0.6,
                                domain=dict(x=[0.08, 0.92], y=[0.12, 0.92]),
                                textinfo="value+percent",
                                textfont=dict(color=THEME["plotly_font"], size=9),
                                marker=dict(
                                    colors=[
                                        AZUL_TEXTO,
                                        "#f43f5e" if ES_OSCURO else "#db2777",
                                    ]
                                ),
                            )
                        )
                        aplicar_estilo_plotly(
                            fig_cr,
                            annotations=[
                                dict(
                                    text=txt_centro,
                                    x=0.5,
                                    y=0.52,
                                    font_size=13,
                                    font_color=THEME["plotly_font"],
                                    font_weight="bold",
                                    showarrow=False,
                                )
                            ],
                            margin=dict(t=4, b=4, l=4, r=4),
                            height=215,
                            showlegend=True,
                            legend=dict(
                                orientation="h",
                                yanchor="bottom",
                                y=-0.16,# ------------------------------------------------------------------------------
# SECCIÓN 8 PESTAÑA: DASHBOARD PRINCIPAL
# ------------------------------------------------------------------------------
with tab_principal:
    import os as _os_lt
    import re as _re_lt
    import json as _json
    from shapely import wkb as _wkb_lt, wkt as _wkt_lt
    from sqlalchemy import create_engine as _create_engine_lt, text as _text_lt
    from streamlit.components.v1 import html as _components_html

    def _resolver_engine_pg_lotes():
        for store in (globals(), dict(st.session_state)):
            for var_name in (
                "engine_pg", "pg_engine", "ENGINE_PG", "engine_postgres",
                "db_engine", "engine_qgis", "pg_conn_engine", "con_pg", "engine",
            ):
                obj = store.get(var_name)
                if obj is not None and hasattr(obj, "connect"):
                    return obj
            for fn_name in (
                "get_pg_engine", "obtener_engine_pg", "get_engine_pg",
                "crear_engine_pg", "obtener_conexion_pg", "conectar_pg",
                "get_engine_qgis", "get_db_engine",
            ):
                fn = store.get(fn_name)
                if callable(fn):
                    try:
                        res = fn()
                        if hasattr(res, "connect"):
                            return res
                    except Exception:
                        pass

        try:
            for sec_key in ("postgres", "postgresql", "pg", "qgis", "supabase", "db"):
                pg_cfg = st.secrets.get(sec_key)
                if pg_cfg:
                    if "url" in pg_cfg and pg_cfg["url"]:
                        return _create_engine_lt(pg_cfg["url"], pool_pre_ping=True)
                    host = pg_cfg.get("host") or "ti.miaa.mx"
                    port = pg_cfg.get("port") or 5432
                    dbname = pg_cfg.get("dbname") or pg_cfg.get("database") or "qgis"
                    user = pg_cfg.get("user") or pg_cfg.get("username")
                    password = pg_cfg.get("password") or ""
                    if user:
                        return _create_engine_lt(
                            f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}",
                            pool_pre_ping=True,
                        )
        except Exception:
            pass

        pg_url_env = _os_lt.getenv("POSTGRES_URL") or _os_lt.getenv("DATABASE_URL")
        if pg_url_env:
            return _create_engine_lt(pg_url_env, pool_pre_ping=True)
        return None

    def _parsear_geom_valor(val):
        if val is None:
            return None
        if isinstance(val, float) and pd.isna(val):
            return None
        if hasattr(val, "geom_type"):
            return val
        if isinstance(val, (bytes, bytearray, memoryview)):
            return _wkb_lt.loads(bytes(val))
        if isinstance(val, str):
            s = val.strip()
            if not s:
                return None
            if s.lower().startswith("0x"):
                s = s[2:]
            if _re_lt.fullmatch(r"[0-9a-fA-F]+", s) and len(s) % 2 == 0:
                return _wkb_lt.loads(bytes.fromhex(s))
            if ";" in s and not s.upper().startswith(("SRID=", "POINT", "LINESTRING", "POLYGON", "MULTI", "GEOMETRYCOLLECTION")):
                s = s.split(";", 1)[1].strip()
            if s.upper().startswith("SRID="):
                s = s.split(";", 1)[1].strip()
            return _wkt_lt.loads(s)
        return None

    @st.cache_data(ttl=300, show_spinner=False)
    def cargar_lotes_pg():
        eng = _resolver_engine_pg_lotes()
        if eng is None:
            return gpd.GeoDataFrame(), "No se encontró engine de PostgreSQL para \"Usuarios\".\"Predios_MR60ZLINK\"."

        sql_exacto = (
            'SELECT id, ST_AsText(geom) AS geom_wkt, fid, "CVE_CAT_OR", '
            '"SHAPE_STAr", "NOM_ASEN", "TIPO", "NOMBRE_COM", "Sector", '
            '"Distrito", "Col_atl", "MR", "Sector_comercial", "Orden_inst" '
            'FROM "Usuarios"."Predios_MR60ZLINK" '
            'WHERE geom IS NOT NULL'
        )
        sql_sin_st = (
            'SELECT id, geom, fid, "CVE_CAT_OR", "SHAPE_STAr", "NOM_ASEN", '
            '"TIPO", "NOMBRE_COM", "Sector", "Distrito", "Col_atl", "MR", '
            '"Sector_comercial", "Orden_inst" '
            'FROM "Usuarios"."Predios_MR60ZLINK" '
            'WHERE geom IS NOT NULL'
        )

        try:
            with eng.connect() as conn:
                try:
                    df_raw = pd.read_sql(_text_lt(sql_exacto), conn)
                    col_g = "geom_wkt"
                except Exception:
                    df_raw = pd.read_sql(_text_lt(sql_sin_st), conn)
                    col_g = "geom"

            if df_raw is None or df_raw.empty:
                return gpd.GeoDataFrame(), "\"Usuarios\".\"Predios_MR60ZLINK\" devolvió 0 filas."

            geoms_parsed = [_parsear_geom_valor(v) for v in df_raw[col_g].tolist()]
            df_clean = df_raw.drop(columns=[c for c in ["geom", "geom_wkt"] if c in df_raw.columns]).copy()
            gdf_out = gpd.GeoDataFrame(df_clean, geometry=geoms_parsed, crs="EPSG:32613")
            gdf_out = gdf_out[gdf_out.geometry.notna() & (~gdf_out.geometry.is_empty)].copy()
            if gdf_out.empty:
                return gpd.GeoDataFrame(), "No se pudo parsear ninguna geometría válida en Predios_MR60ZLINK."
            return gdf_out, ""
        except Exception as exc:
            return gpd.GeoDataFrame(), str(exc)

    gdf_levantamientos_src = cargar_levantamientos_pg()
    gdf_lotes_src, err_lotes_msg = cargar_lotes_pg()
    if err_lotes_msg and (gdf_lotes_src is None or gdf_lotes_src.empty):
        st.caption(f"⚠️ Capa Lotes (\"Usuarios\".\"Predios_MR60ZLINK\"): {err_lotes_msg}")

    def _normalizar_predio_viv(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ""
        s = str(val).strip().upper()
        if s in ("", "NONE", "NAN", "NULL", "NAT"):
            return ""
        try:
            f_val = float(s)
            if f_val.is_integer():
                return str(int(f_val))
        except Exception:
            pass
        return s

    def _coord_valida(lat_v, lon_v):
        try:
            if lat_v is None or lon_v is None:
                return False
            la = float(lat_v)
            lo = float(lon_v)
            if not (np.isfinite(la) and np.isfinite(lo)):
                return False
            if la == 0.0 and lo == 0.0:
                return False
            if abs(la) <= 90.0 and abs(lo) <= 180.0:
                return True
            if abs(lo) <= 90.0 and abs(la) <= 180.0:
                return True
            if abs(la) > 180.0 or abs(lo) > 180.0:
                return True
            return False
        except Exception:
            return False

    @st.cache_data(show_spinner=False)
    def _obtener_predios_levantados_con_coord(firma_lev_p, _gdf_lev_in):
        validos = set()
        if _gdf_lev_in is None or getattr(_gdf_lev_in, "empty", True):
            return validos

        col_pv = next(
            (c for c in ["Predio_Viv", "predio_viv", "PREDIO_VIV"] if c in _gdf_lev_in.columns),
            None,
        )
        if not col_pv:
            return validos

        n_rows = len(_gdf_lev_in)
        mask_ok = np.zeros(n_rows, dtype=bool)

        for c_lat, c_lon in [("latitud", "longitud"), ("Latitud", "Longitud")]:
            if c_lat in _gdf_lev_in.columns and c_lon in _gdf_lev_in.columns:
                la_arr = pd.to_numeric(_gdf_lev_in[c_lat], errors="coerce").to_numpy(dtype=np.float64)
                lo_arr = pd.to_numeric(_gdf_lev_in[c_lon], errors="coerce").to_numpy(dtype=np.float64)
                m_xy = (
                    np.isfinite(la_arr)
                    & np.isfinite(lo_arr)
                    & ~((la_arr == 0.0) & (lo_arr == 0.0))
                    & (
                        ((np.abs(la_arr) <= 90.0) & (np.abs(lo_arr) <= 180.0))
                        | ((np.abs(lo_arr) <= 90.0) & (np.abs(la_arr) <= 180.0))
                        | ((np.abs(la_arr) > 180.0) | (np.abs(lo_arr) > 180.0))
                    )
                )
                mask_ok |= m_xy

        geom_col = None
        if isinstance(_gdf_lev_in, gpd.GeoDataFrame):
            if "geom" in _gdf_lev_in.columns:
                geom_col = "geom"
            elif _gdf_lev_in.geometry.name in _gdf_lev_in.columns:
                geom_col = _gdf_lev_in.geometry.name

        if geom_col is not None and not np.all(mask_ok):
            geoms_arr = _gdf_lev_in[geom_col].to_numpy()
            for i in np.flatnonzero(~mask_ok):
                g_val = geoms_arr[i]
                if g_val is not None and not getattr(g_val, "is_empty", True):
                    try:
                        pt_g = g_val.representative_point()
                        if _coord_valida(pt_g.y, pt_g.x):
                            mask_ok[i] = True
                    except Exception:
                        pass

        pv_series = _gdf_lev_in.loc[mask_ok, col_pv].dropna()
        for raw_v in pv_series.tolist():
            norm_v = _normalizar_predio_viv(raw_v)
            if norm_v:
                validos.add(norm_v)

        return validos

    def _formato_badge_conteo(n):
        n_int = int(n)
        if n_int >= 1000:
            val_k = round(n_int / 1000.0, 1)
            txt_k = f"{val_k:.1f}".rstrip("0").rstrip(".")
            return f"{txt_k}k"
        return f"{n_int:,}"

    def _extraer_fid_prop(props):
        if not isinstance(props, dict):
            return None
        raw_id = props.get("fid", props.get("id"))
        if raw_id is None or str(raw_id).strip() == "":
            return None
        s_id = str(raw_id).strip()
        try:
            return str(int(float(s_id)))
        except Exception:
            return s_id

    def _norm_sec_com(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ""
        s = str(val).strip().upper()
        if s in ("", "NONE", "NAN", "NULL", "N/D"):
            return ""
        try:
            if "_limpiar_sector" in globals() and callable(globals()["_limpiar_sector"]):
                s = str(globals()["_limpiar_sector"](s)).strip().upper()
        except Exception:
            pass
        return _re_lt.sub(r"\s+", " ", s)

    @st.cache_data(show_spinner=False)
    def _preparar_gdf_wgs84(firma_g, _gdf_in, geom_col_name="geom", filtrar_coord_validas=False):
        if _gdf_in is None or getattr(_gdf_in, "empty", True):
            return None
        if not isinstance(_gdf_in, gpd.GeoDataFrame):
            return None
        g_tmp = _gdf_in.copy()
        if geom_col_name in g_tmp.columns and g_tmp.geometry.name != geom_col_name:
            g_tmp = g_tmp.set_geometry(geom_col_name)
        g_tmp = g_tmp[g_tmp.geometry.notna() & (~g_tmp.geometry.is_empty)].copy()
        if g_tmp.empty:
            return None

        try:
            g_tmp["geometry"] = g_tmp.geometry.buffer(0)
            g_tmp = g_tmp[g_tmp.geometry.notna() & (~g_tmp.geometry.is_empty)].copy()
        except Exception:
            pass

        if g_tmp.empty:
            return None

        if g_tmp.crs is None:
            try:
                b0 = g_tmp.total_bounds
                if abs(float(b0[0])) > 180 or abs(float(b0[1])) > 90:
                    g_tmp = g_tmp.set_crs("EPSG:32613", allow_override=True).to_crs("EPSG:4326")
                else:
                    g_tmp = g_tmp.set_crs("EPSG:4326", allow_override=True)
            except Exception:
                g_tmp = g_tmp.set_crs("EPSG:4326", allow_override=True)
        elif str(g_tmp.crs) != "EPSG:4326":
            g_tmp = g_tmp.to_crs("EPSG:4326")

        if filtrar_coord_validas and not g_tmp.empty:
            pts_rep = g_tmp.geometry.representative_point()
            px = pts_rep.x.to_numpy(dtype=np.float64)
            py = pts_rep.y.to_numpy(dtype=np.float64)
            mask_valid = (
                np.isfinite(px)
                & np.isfinite(py)
                & ~((px == 0.0) & (py == 0.0))
                & (py >= -90.0)
                & (py <= 90.0)
                & (px >= -180.0)
                & (px <= 180.0)
            )
            g_tmp = g_tmp.iloc[mask_valid].copy()

        if g_tmp.empty:
            return None

        cols_drop = [
            c for c in g_tmp.columns
            if c != g_tmp.geometry.name and pd.api.types.is_datetime64_any_dtype(g_tmp[c])
        ]
        if cols_drop:
            g_tmp = g_tmp.drop(columns=cols_drop)
        return g_tmp

    @st.cache_data(show_spinner=False)
    def _precalcular_modo_dashboard(
        modo_p,
        firma_df,
        firma_metas,
        firma_mr,
        firma_col,
        firma_lev,
        firma_lotes,
        es_oscuro_flag,
        azul_texto_val,
        meta_tot_val,
        lat_c_val,
        lon_c_val,
        _df_filt,
        _df_metas_filt,
        _gdf_mr,
        _gdf_col,
        _gdf_lev,
        _gdf_lotes,
        _theme_snap,
    ):
        colores_pol_paleta = [
            "#22c55e", "#3b82f6", "#f59e0b", "#ec4899", "#8b5cf6",
            "#06b6d4", "#ef4444", "#84cc16", "#f97316", "#14b8a6",
            "#a855f7", "#eab308", "#10b981", "#6366f1", "#f43f5e",
            "#0ea5e9", "#d946ef", "#eab308", "#16a34a", "#2563eb",
        ]

        predios_levantados_set = _obtener_predios_levantados_con_coord(firma_lev, _gdf_lev)
        gdf_lev_wgs = _preparar_gdf_wgs84(
            firma_lev, _gdf_lev, geom_col_name="geom", filtrar_coord_validas=True
        )
        gdf_lotes_wgs = _preparar_gdf_wgs84(
            firma_lotes, _gdf_lotes, geom_col_name="geometry", filtrar_coord_validas=True
        )

        gdf_mr_prep = None
        if _gdf_mr is not None and not _gdf_mr.empty:
            gdf_mr_prep = _gdf_mr.copy()
            gdf_mr_prep["_fid_key"] = [
                _extraer_fid_prop(row) or str(idx)
                for idx, row in gdf_mr_prep.iterrows()
            ]
            bounds_mr = gdf_mr_prep.total_bounds
            base_map_lon = float((bounds_mr[0] + bounds_mr[2]) / 2.0)
            base_map_lat = float((bounds_mr[1] + bounds_mr[3]) / 2.0)
        else:
            base_map_lon = float(lon_c_val)
            base_map_lat = float(lat_c_val)

        lev_por_pol = {}
        if gdf_mr_prep is not None and not gdf_mr_prep.empty and gdf_lev_wgs is not None and not gdf_lev_wgs.empty:
            gdf_lev_pts = gdf_lev_wgs.copy()
            gdf_lev_pts["geometry"] = gdf_lev_pts.geometry.representative_point()
            joined_lev = gpd.sjoin(
                gdf_lev_pts,
                gdf_mr_prep[["_fid_key", "geometry"]],
                how="inner",
                predicate="within",
            )
            if not joined_lev.empty:
                c_pv_l = next((c for c in ["Predio_Viv", "predio_viv", "PREDIO_VIV"] if c in gdf_lev_wgs.columns), None)
                c_sr_l = next((c for c in ["serie", "serieMedidor"] if c in gdf_lev_wgs.columns), None)
                for fk_l, grp_l in joined_lev.groupby("_fid_key"):
                    idx_u = grp_l.index.unique()
                    sub_l = gdf_lev_wgs.loc[idx_u]
                    pts_l = gdf_lev_pts.loc[idx_u].geometry
                    lats_l = pts_l.y.to_numpy(dtype=np.float64)
                    lons_l = pts_l.x.to_numpy(dtype=np.float64)
                    pv_arr = sub_l[c_pv_l].fillna("").astype(str).to_numpy() if c_pv_l else np.full(len(idx_u), "")
                    sr_arr = sub_l[c_sr_l].fillna("").astype(str).to_numpy() if c_sr_l else np.full(len(idx_u), "")
                    mid_arr = sub_l["medidorId"].fillna("").astype(str).to_numpy() if "medidorId" in sub_l.columns else np.full(len(idx_u), "")
                    usu_arr = sub_l["usuarioNombre"].fillna("").astype(str).to_numpy() if "usuarioNombre" in sub_l.columns else np.full(len(idx_u), "")
                    fec_arr = sub_l["fechaRegistro"].fillna("").astype(str).to_numpy() if "fechaRegistro" in sub_l.columns else np.full(len(idx_u), "")

                    lev_por_pol[str(fk_l)] = [
                        {
                            "lat": float(lats_l[k]),
                            "lon": float(lons_l[k]),
                            "predio": str(pv_arr[k]),
                            "serie": str(sr_arr[k]),
                            "medidor_id": str(mid_arr[k]),
                            "usuario": str(usu_arr[k]),
                            "fecha": str(fec_arr[k]),
                        }
                        for k in range(len(idx_u))
                    ]

        lotes_por_pol = {}
        if gdf_mr_prep is not None and not gdf_mr_prep.empty and gdf_lotes_wgs is not None and not gdf_lotes_wgs.empty:
            gdf_lotes_rep = gdf_lotes_wgs.copy()
            gdf_lotes_rep["geometry"] = gdf_lotes_rep.geometry.representative_point()
            pts_lt_all = gdf_lotes_rep.geometry
            lats_lt_all = pts_lt_all.y.to_numpy(dtype=np.float64)
            lons_lt_all = pts_lt_all.x.to_numpy(dtype=np.float64)

            n_lt = len(gdf_lotes_wgs)
            id_lt_arr = gdf_lotes_wgs["id"].fillna("").astype(str).to_numpy() if "id" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            fid_lt_arr = gdf_lotes_wgs["fid"].fillna("").astype(str).to_numpy() if "fid" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            cve_lt_arr = gdf_lotes_wgs["CVE_CAT_OR"].fillna("").astype(str).to_numpy() if "CVE_CAT_OR" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            nom_asen_arr = gdf_lotes_wgs["NOM_ASEN"].fillna("").astype(str).to_numpy() if "NOM_ASEN" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            tipo_lt_arr = gdf_lotes_wgs["TIPO"].fillna("").astype(str).to_numpy() if "TIPO" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            nom_com_arr = gdf_lotes_wgs["NOMBRE_COM"].fillna("").astype(str).to_numpy() if "NOMBRE_COM" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            sec_num_lt_arr = gdf_lotes_wgs["Sector"].fillna("").astype(str).to_numpy() if "Sector" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            dist_lt_arr = gdf_lotes_wgs["Distrito"].fillna("").astype(str).to_numpy() if "Distrito" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            col_lt_arr = gdf_lotes_wgs["Col_atl"].fillna("").astype(str).to_numpy() if "Col_atl" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            mr_lt_arr = gdf_lotes_wgs["MR"].fillna("").astype(str).to_numpy() if "MR" in gdf_lotes_wgs.columns else np.full(n_lt, "")
            sec_lt_arr = (
                gdf_lotes_wgs["Sector_comercial"].fillna("").astype(str).map(_norm_sec_com).to_numpy()
                if "Sector_comercial" in gdf_lotes_wgs.columns
                else np.full(n_lt, "")
            )
            orden_lt_arr = gdf_lotes_wgs["Orden_inst"].fillna("").astype(str).to_numpy() if "Orden_inst" in gdf_lotes_wgs.columns else np.full(n_lt, "")

            def _item_lote(pos_i):
                return {
                    "lat": float(lats_lt_all[pos_i]),
                    "lon": float(lons_lt_all[pos_i]),
                    "id_lote": str(id_lt_arr[pos_i]),
                    "fid_lote": str(fid_lt_arr[pos_i]),
                    "cve_cat": str(cve_lt_arr[pos_i]),
                    "nom_asen": str(nom_asen_arr[pos_i]),
                    "tipo": str(tipo_lt_arr[pos_i]),
                    "nombre_com": str(nom_com_arr[pos_i]),
                    "sector": str(sec_num_lt_arr[pos_i]),
                    "distrito": str(dist_lt_arr[pos_i]),
                    "colonia": str(col_lt_arr[pos_i]),
                    "mr": str(mr_lt_arr[pos_i]),
                    "sector_com": str(sec_lt_arr[pos_i]),
                    "orden_inst": str(orden_lt_arr[pos_i]),
                }

            pos_by_sec = {}
            for pos_i, s_k in enumerate(sec_lt_arr):
                if s_k:
                    pos_by_sec.setdefault(s_k, []).append(pos_i)

            for _, r_p in gdf_mr_prep.iterrows():
                fk_p = str(r_p["_fid_key"])
                sec_p_norm = _norm_sec_com(r_p["Sector_comercial"]) if "Sector_comercial" in r_p.index else ""
                if sec_p_norm and sec_p_norm in pos_by_sec:
                    lotes_por_pol[fk_p] = [_item_lote(i_pos) for i_pos in pos_by_sec[sec_p_norm]]

            if len(lotes_por_pol) < len(gdf_mr_prep):
                try:
                    joined_lotes = gpd.sjoin(
                        gdf_lotes_rep,
                        gdf_mr_prep[["_fid_key", "geometry"]],
                        how="inner",
                        predicate="intersects",
                    )
                    if not joined_lotes.empty:
                        pos_lookup = {idx_val: pos_k for pos_k, idx_val in enumerate(gdf_lotes_rep.index)}
                        for fk_lt, grp_lt in joined_lotes.groupby("_fid_key"):
                            fk_s = str(fk_lt)
                            if fk_s not in lotes_por_pol or not lotes_por_pol[fk_s]:
                                pos_list = [
                                    pos_lookup[idx_val]
                                    for idx_val in grp_lt.index.unique()
                                    if idx_val in pos_lookup
                                ]
                                lotes_por_pol[fk_s] = [_item_lote(p_i) for p_i in pos_list]
                except Exception:
                    pass

        col_geojson_str = (
            _gdf_col.to_json()
            if _gdf_col is not None and not _gdf_col.empty
            else "null"
        )

        if _df_metas_filt is not None and not _df_metas_filt.empty:
            df_meta_base = _df_metas_filt.groupby(
                ["Colonia_ATL", "Poligono_de_instalacion"], as_index=False
            )["Usuarios_nueva_instalacion"].sum()
            df_meta_base["colonia_key"] = (
                df_meta_base["Colonia_ATL"].astype(str).str.strip().str.upper()
            )
        else:
            df_meta_base = pd.DataFrame(
                columns=["Colonia_ATL", "Poligono_de_instalacion", "Usuarios_nueva_instalacion", "colonia_key"]
            )

        if _df_filt is not None and not _df_filt.empty and "usuarioExterno" in _df_filt.columns:
            ext_mask_all = _df_filt["usuarioExterno"].to_numpy(dtype=bool)
            if modo_p == "Miaa":
                df_sub = _df_filt.iloc[~ext_mask_all]
            elif modo_p == "Externo":
                df_sub = _df_filt.iloc[ext_mask_all]
            else:
                df_sub = _df_filt
        else:
            df_sub = _df_filt if _df_filt is not None else pd.DataFrame()

        if not df_sub.empty and "usuarioExterno" in df_sub.columns:
            ext_m = df_sub["usuarioExterno"].to_numpy(dtype=bool)
            tot_ext = int(ext_m.sum())
            tot_miaa = int((~ext_m).sum())
        else:
            tot_ext = 0
            tot_miaa = 0

        tot_inst = len(df_sub)
        pct_av = round((tot_inst / meta_tot_val) * 100, 2) if meta_tot_val > 0 else 0.0
        sin_crd = (
            int(df_sub["latitud"].isna().sum())
            if not df_sub.empty and "latitud" in df_sub.columns
            else 0
        )
        tot_anom = (
            int((df_sub["anomalia_nombre"] != "SIN ANOMALÍA / REGULAR").sum())
            if not df_sub.empty and "anomalia_nombre" in df_sub.columns
            else 0
        )

        if not df_meta_base.empty:
            if not df_sub.empty and "colonia" in df_sub.columns:
                col_k = df_sub["colonia"].astype(str).str.strip().str.upper()
                conteo_c = (
                    col_k.value_counts()
                    .rename_axis("colonia_key")
                    .reset_index(name="Med_Instalados_API")
                )
            else:
                conteo_c = pd.DataFrame(columns=["colonia_key", "Med_Instalados_API"])

            df_ef = pd.merge(df_meta_base, conteo_c, on="colonia_key", how="left")
            df_ef["Med_Instalados_API"] = df_ef["Med_Instalados_API"].fillna(0).astype(int)
            denom_e = df_ef["Usuarios_nueva_instalacion"].to_numpy(dtype=float)
            numer_e = df_ef["Med_Instalados_API"].to_numpy(dtype=float)
            pct_e = np.where(denom_e > 0, (numer_e / denom_e) * 100.0, 0.0)
            df_ef["pct_sort"] = pct_e
            df_ef = df_ef.sort_values(by="pct_sort", ascending=False).reset_index(drop=True)
            df_ef["%"] = df_ef["pct_sort"].round(2).astype(str) + "%"
            df_ef = df_ef.rename(
                columns={
                    "Colonia_ATL": "Colonia",
                    "Usuarios_nueva_instalacion": "Med. a instalar",
                    "Med_Instalados_API": "Med. instalados",
                    "Poligono_de_instalacion": "Polígono",
                }
            )[["Colonia", "Med. a instalar", "Med. instalados", "%", "Polígono"]]
        else:
            df_ef = pd.DataFrame(
                columns=["Colonia", "Med. a instalar", "Med. instalados", "%", "Polígono"]
            )

        if not df_sub.empty and "latitud" in df_sub.columns and "longitud" in df_sub.columns:
            df_coords = df_sub.dropna(subset=["latitud", "longitud"]).copy()
        else:
            df_coords = df_sub.iloc[0:0].copy() if not df_sub.empty else pd.DataFrame()

        pts_por_pol = {}
        pol_js = []
        m_lat_v, m_lon_v = base_map_lat, base_map_lon

        if gdf_mr_prep is not None and not gdf_mr_prep.empty:
            if not df_coords.empty:
                gdf_pts = gpd.GeoDataFrame(
                    df_coords,
                    geometry=gpd.points_from_xy(
                        df_coords["longitud"].to_numpy(dtype=np.float64),
                        df_coords["latitud"].to_numpy(dtype=np.float64),
                    ),
                    crs="EPSG:4326",
                )
                joined = gpd.sjoin(
                    gdf_pts,
                    gdf_mr_prep[["_fid_key", "geometry"]],
                    how="inner",
                    predicate="within",
                )
                if not joined.empty:
                    fecha_s = (
                        pd.to_datetime(df_coords["fechaInstalacion"], errors="coerce")
                        .dt.strftime("%d/%m/%Y")
                        .fillna("")
                        if "fechaInstalacion" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    nom_s = (
                        df_coords["nombreCliente"].fillna("").astype(str)
                        if "nombreCliente" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_pred_inst = next(
                        (c for c in ["predio_viv", "Predio_Viv", "PREDIO_VIV"] if c in df_coords.columns),
                        None,
                    )
                    pred_s = (
                        df_coords[col_pred_inst].fillna("").astype(str)
                        if col_pred_inst
                        else pd.Series("", index=df_coords.index)
                    )
                    dom_s = (
                        df_coords["domicilio"].fillna("").astype(str)
                        if "domicilio" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_s = (
                        df_coords["colonia"].fillna("").astype(str)
                        if "colonia" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    niv_s = (
                        df_coords["nivel"].fillna("").astype(str)
                        if "nivel" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    col_ser = next(
                        (c for c in ["serieMedidor", "serie"] if c in df_coords.columns), None
                    )
                    ser_s = (
                        df_coords[col_ser].fillna("").astype(str)
                        if col_ser
                        else pd.Series("", index=df_coords.index)
                    )
                    lug_s = (
                        df_coords["tipo_instalacion_nombre"].fillna("").astype(str)
                        if "tipo_instalacion_nombre" in df_coords.columns
                        else pd.Series("", index=df_coords.index)
                    )
                    ext_s = (
                        df_coords["usuarioExterno"].fillna(False).astype(bool)
                        if "usuarioExterno" in df_coords.columns
                        else pd.Series(False, index=df_coords.index)
                    )

                    color_miaa_hex = "#d400ff" if es_oscuro_flag else "#9333ea"
                    for fk, grp in joined.groupby("_fid_key"):
                        lista_pts = []
                        for idx_pt in grp.index.unique():
                            row_pt = df_coords.loc[idx_pt]
                            es_ext_v = bool(ext_s.loc[idx_pt])
                            pred_raw_v = str(pred_s.loc[idx_pt])
                            pred_norm_v = _normalizar_predio_viv(pred_raw_v)
                            lat_f = float(row_pt["latitud"])
                            lon_f = float(row_pt["longitud"])
                            coord_ok_pt = _coord_valida(lat_f, lon_f)
                            esta_levantado_v = (
                                coord_ok_pt
                                and pred_norm_v != ""
                                and pred_norm_v in predios_levantados_set
                            )
                            if not esta_levantado_v:
                                color_pt = "#ef4444"
                                estado_lev_txt = "NO LEVANTADO"
                            else:
                                color_pt = "#f59e0b" if es_ext_v else color_miaa_hex
                                estado_lev_txt = "Levantado"

                            lista_pts.append({
                                "lat": lat_f,
                                "lon": lon_f,
                                "ext": es_ext_v,
                                "levantado": esta_levantado_v,
                                "estado_lev": estado_lev_txt,
                                "color": color_pt,
                                "nombre": str(nom_s.loc[idx_pt]),
                                "predio": pred_raw_v,
                                "dom": str(dom_s.loc[idx_pt]),
                                "col": str(col_s.loc[idx_pt]),
                                "niv": str(niv_s.loc[idx_pt]),
                                "ser": str(ser_s.loc[idx_pt]),
                                "fec": str(fecha_s.loc[idx_pt]),
                                "lug": str(lug_s.loc[idx_pt]),
                            })
                        pts_por_pol[str(fk)] = lista_pts

            gdf_mr_c = gdf_mr_prep.copy()
            meta_por_fid = {}
            inst_por_fid = {}
            sector_por_fid = {}

            for _, r_p in gdf_mr_c.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(len(pts_por_pol.get(fk_p, [])))
                inst_por_fid[fk_p] = max(inst_por_fid.get(fk_p, 0), cant_p)

                val_med = r_p["Medidores"] if "Medidores" in r_p.index else 0
                try:
                    num_med = int(round(float(val_med))) if pd.notna(val_med) else 0
                except Exception:
                    num_med = 0
                meta_por_fid[fk_p] = max(meta_por_fid.get(fk_p, 0), num_med)

                sec_raw = r_p["Sector_comercial"] if "Sector_comercial" in r_p.index else None
                sector_por_fid[fk_p] = (
                    _limpiar_sector(sec_raw)
                    if pd.notna(sec_raw) and str(sec_raw).strip()
                    else "N/D"
                )

            sector_lista, inst_lista, db_lista, porc_lista, color_porc_lista = [], [], [], [], []
            for _, r_p in gdf_mr_c.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(len(pts_por_pol.get(fk_p, [])))
                meta_p = int(meta_por_fid.get(fk_p, 0))
                sec_p = sector_por_fid.get(fk_p, "N/D")
                pct_p = round((cant_p / meta_p) * 100.0, 1) if meta_p > 0 else 0.0

                sector_lista.append(sec_p)
                inst_lista.append(cant_p)
                db_lista.append(meta_p)
                porc_lista.append(pct_p)

                if pct_p >= 70.0:
                    color_porc_lista.append("#22a05b")
                elif pct_p >= 35.0:
                    color_porc_lista.append("#d69e2e")
                else:
                    color_porc_lista.append("#e5534b")

            gdf_mr_c["_sector_txt"] = sector_lista
            gdf_mr_c["_med_instalados"] = inst_lista
            gdf_mr_c["_med_db"] = db_lista
            gdf_mr_c["porc_instalacion"] = porc_lista
            gdf_mr_c["_color_porc"] = color_porc_lista
            gdf_geojson_str = gdf_mr_c.drop(columns=["_fid_key", "geom"], errors="ignore").to_json()

            for i_p, (_, r_p) in enumerate(gdf_mr_c.iterrows()):
                geom_p = r_p.geometry
                if geom_p is None or geom_p.is_empty:
                    continue
                fk_p = str(r_p["_fid_key"])
                pts_p = pts_por_pol.get(fk_p, [])
                lev_p = lev_por_pol.get(fk_p, [])
                lotes_p = lotes_por_pol.get(fk_p, [])
                cant_p = len(pts_p)
                if cant_p <= 0 and len(lev_p) <= 0 and len(lotes_p) <= 0:
                    continue
                pt_rep = geom_p.representative_point()
                pol_js.append({
                    "fid": fk_p,
                    "lat": float(pt_rep.y),
                    "lon": float(pt_rep.x),
                    "cant": cant_p,
                    "porc": float(r_p["porc_instalacion"]),
                    "badge": _formato_badge_conteo(cant_p),
                    "color": colores_pol_paleta[i_p % len(colores_pol_paleta)],
                    "puntos": pts_p,
                    "levantamientos": lev_p,
                    "lotes": lotes_p,
                })
        else:
            gdf_geojson_str = "null"
            if not df_coords.empty:
                m_lat_v = float(df_coords["latitud"].mean())
                m_lon_v = float(df_coords["longitud"].mean())

        api_key = "cb1_26ji_1_864817f3cb73c0bdbe0daccd"
        badge_bg = "#1e3a5f" if not es_oscuro_flag else "#0f2942"
        badge_border = "#ffffff" if not es_oscuro_flag else "#38bdf8"
        tile_osm = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        tile_dark = f"https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}.png?key={api_key}"
        tile_sat = "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}"
        tile_light = f"https://{{s}}.basemaps.cartocdn.com/rastertiles/light_all/{{z}}/{{x}}/{{y}}.png?key={api_key}"

        mapa_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body {{
                    margin: 0; padding: 0; width: 100%; height: 100%;
                    background: {_theme_snap["card_bg"]};
                }}
                #map {{
                    width: 100%; height: 100%;
                    background: {_theme_snap["card_bg"]};
                }}
                .leaflet-control-attribution {{ display: none !important; }}
                .pol-badge-circle {{
                    box-sizing: border-box;
                    background-color: {badge_bg};
                    color: #ffffff;
                    border: 2.5px solid {badge_border};
                    border-radius: 50%;
                    width: 38px;
                    height: 38px;
                    padding: 0;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-family: sans-serif;
                    font-size: 11px;
                    font-weight: 800;
                    box-shadow: 0 3px 8px rgba(0,0,0,0.35);
                    white-space: nowrap;
                    transform: translate(-50%, -50%);
                    cursor: pointer;
                    transition: transform 0.15s ease, border-color 0.15s ease;
                }}
                .pol-badge-circle:hover {{
                    transform: translate(-50%, -50%) scale(1.12);
                }}
                .pol-badge-active {{
                    border-color: #facc15 !important;
                    background-color: #0284c7 !important;
                    transform: translate(-50%, -50%) scale(1.15);
                }}
                .btn-fullscreen-map {{
                    position: absolute;
                    top: 10px;
                    right: 10px;
                    z-index: 100000;
                    width: 32px;
                    height: 32px;
                    background: {_theme_snap["card_bg"]};
                    color: {_theme_snap["text"]};
                    border: 1px solid {_theme_snap["border"]};
                    border-radius: 6px;
                    font-family: sans-serif;
                    font-size: 15px;
                    font-weight: 700;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                }}
                .left-actions-stack {{
                    position: absolute;
                    bottom: 10px;
                    left: 10px;
                    z-index: 100000;
                    display: flex;
                    flex-direction: column;
                    gap: 6px;
                }}
                .btn-map-action {{
                    background: {_theme_snap["card_bg"]};
                    color: {_theme_snap["text"]};
                    border: 1px solid {_theme_snap["border"]};
                    border-radius: 6px;
                    padding: 5px 10px;
                    font-family: sans-serif;
                    font-size: 11px;
                    font-weight: 700;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                    text-align: left;
                }}
                .btn-map-action:hover {{
                    filter: brightness(0.95);
                }}
                #btnResetPts {{
                    display: none;
                }}
                .leaflet-popup-content-wrapper, .leaflet-popup-tip {{
                    background-color: {_theme_snap["popup_bg"]} !important;
                    color: {_theme_snap["popup_text"]} !important;
                    border: 1px solid {_theme_snap["popup_border"]} !important;
                }}
                .pol-popup-grid {{
                    font-size: 11px;
                    line-height: 1.38;
                    color: {_theme_snap["popup_text"]};
                    min-width: 215px;
                    max-height: 240px;
                    overflow-y: auto;
                }}
                .pol-popup-title {{
                    font-size: 12px;
                    font-weight: 700;
                    margin-bottom: 5px;
                    padding-bottom: 3px;
                    border-bottom: 1px solid {_theme_snap["popup_border"]};
                }}
                .pol-popup-row {{
                    display: flex;
                    justify-content: space-between;
                    gap: 10px;
                    padding: 1.5px 0;
                }}
                .pol-popup-k {{
                    font-weight: 600;
                    opacity: 0.85;
                }}
                .pol-popup-v {{
                    font-weight: 700;
                    text-align: right;
                }}
            </style>
        </head>
        <body>
            <div id="map"></div>
            <button id="btnFsMap" class="btn-fullscreen-map" title="Pantalla completa" onclick="toggleFullscreenMap()">⛶</button>
            <div class="left-actions-stack">
                <button id="btnShowAllPts" class="btn-map-action" onclick="mostrarTodosPuntos()">
                    Mostrar todos
                </button>
                <button id="btnResetPts" class="btn-map-action" onclick="togglePoligono(null, null, false)">
                    ✖ Ocultar puntos
                </button>
            </div>
            <script>
                const canvasRenderer = L.canvas({{ padding: 0.5 }});
                const map = L.map('map', {{ renderer: canvasRenderer }}).setView([{m_lat_v}, {m_lon_v}], 12);

                const baseOsm = L.tileLayer('{tile_osm}', {{ maxZoom: 19 }});
                const baseDark = L.tileLayer('{tile_dark}', {{ subdomains: 'abcd', maxZoom: 20 }});
                const baseSat = L.tileLayer('{tile_sat}', {{ maxZoom: 20 }});
                const baseLight = L.tileLayer('{tile_light}', {{ subdomains: 'abcd', maxZoom: 20 }});

                ({ "false" if es_oscuro_flag else "true" }) ? baseOsm.addTo(map) : baseDark.addTo(map);

                let isFsFallback = false;
                let savedIframeStyle = null;

                function findOwnIframe() {{
                    try {{
                        const iframes = window.parent.document.querySelectorAll('iframe');
                        for (const ifr of iframes) {{
                            if (ifr.contentWindow === window) return ifr;
                        }}
                    }} catch (e) {{}}
                    return null;
                }}

                function applyFallbackExpand(expand) {{
                    const ifr = findOwnIframe();
                    if (!ifr) return;
                    if (expand) {{
                        if (!savedIframeStyle) {{
                            savedIframeStyle = {{
                                position: ifr.style.position,
                                top: ifr.style.top,
                                left: ifr.style.left,
                                width: ifr.style.width,
                                height: ifr.style.height,
                                zIndex: ifr.style.zIndex,
                                background: ifr.style.background
                            }};
                        }}
                        ifr.style.position = 'fixed';
                        ifr.style.top = '0px';
                        ifr.style.left = '0px';
                        ifr.style.width = '100vw';
                        ifr.style.height = '100vh';
                        ifr.style.zIndex = '999999';
                        ifr.style.background = '{_theme_snap["card_bg"]}';
                    }} else if (savedIframeStyle) {{
                        ifr.style.position = savedIframeStyle.position;
                        ifr.style.top = savedIframeStyle.top;
                        ifr.style.left = savedIframeStyle.left;
                        ifr.style.width = savedIframeStyle.width;
                        ifr.style.height = savedIframeStyle.height;
                        ifr.style.zIndex = savedIframeStyle.zIndex;
                        ifr.style.background = savedIframeStyle.background;
                    }}
                    setTimeout(function() {{ map.invalidateSize(); }}, 120);
                }}

                function toggleFullscreenMap() {{
                    const ifr = findOwnIframe();
                    const targetEl = ifr || document.documentElement;
                    const fsDoc = (ifr && ifr.ownerDocument) ? ifr.ownerDocument : document;
                    const currentFs = fsDoc.fullscreenElement || fsDoc.webkitFullscreenElement || document.fullscreenElement || document.webkitFullscreenElement;

                    if (!currentFs && !isFsFallback) {{
                        const req = targetEl.requestFullscreen || targetEl.webkitRequestFullscreen || document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
                        if (req) {{
                            Promise.resolve(req.call(targetEl)).catch(function() {{
                                isFsFallback = true;
                                applyFallbackExpand(true);
                            }});
                        }} else {{
                            isFsFallback = true;
                            applyFallbackExpand(true);
                        }}
                        document.getElementById('btnFsMap').innerHTML = '✕';
                    }} else {{
                        const exitReq = fsDoc.exitFullscreen || fsDoc.webkitExitFullscreen || document.exitFullscreen || document.webkitExitFullscreen;
                        if (currentFs && exitReq) {{
                            Promise.resolve(exitReq.call(fsDoc)).catch(function() {{}});
                        }}
                        isFsFallback = false;
                        applyFallbackExpand(false);
                        document.getElementById('btnFsMap').innerHTML = '⛶';
                    }}
                    setTimeout(function() {{ map.invalidateSize(); }}, 150);
                }}

                document.addEventListener('fullscreenchange', function() {{
                    const active = !!(document.fullscreenElement || isFsFallback);
                    document.getElementById('btnFsMap').innerHTML = active ? '✕' : '⛶';
                    setTimeout(function() {{ map.invalidateSize(); }}, 120);
                }});

                const polGeojson = {gdf_geojson_str};
                const colGeojson = {col_geojson_str};
                const poligonosData = {_json.dumps(pol_js)};

                const polLayerMap = {{}};
                const polPopupMap = {{}};
                const ptsExtLayerMap = {{}};
                const ptsMiaaLayerMap = {{}};
                const ptsLevLayerMap = {{}};
                const lotesLayerMap = {{}};
                const badgeElMap = {{}};
                let activoFid = null;

                const fgPolMr = L.layerGroup().addTo(map);
                const fgPorcInst = L.layerGroup();
                const fgColonias = L.layerGroup();
                const fgBadges = L.layerGroup().addTo(map);
                const fgExtActivo = L.layerGroup().addTo(map);
                const fgMiaaActivo = L.layerGroup().addTo(map);
                const fgLevActivo = L.layerGroup();
                const fgLotesActivo = L.layerGroup().addTo(map);

                if (colGeojson) {{
                    L.geoJSON(colGeojson, {{
                        renderer: canvasRenderer,
                        style: {{ color: '{azul_texto_val}', weight: 1.1, fillOpacity: 0.05 }}
                    }}).addTo(fgColonias);
                }}

                function extraerFid(props) {{
                    if (!props) return null;
                    const raw = props.fid !== undefined && props.fid !== null ? props.fid : props.id;
                    if (raw === undefined || raw === null || String(raw).trim() === '') return null;
                    const num = Number(raw);
                    return !isNaN(num) && String(raw).trim() !== '' ? String(Math.trunc(num)) : String(raw).trim();
                }}

                function pickCampo(props, candidates) {{
                    if (!props) return 'N/D';
                    for (const k of candidates) {{
                        if (props[k] !== undefined && props[k] !== null && String(props[k]).trim() !== '') {{
                            return String(props[k]);
                        }}
                    }}
                    return 'N/D';
                }}

                function filaPopup(etiqueta, valor) {{
                    return `<div class="pol-popup-row"><span class="pol-popup-k">${{etiqueta}}:</span><span class="pol-popup-v">${{valor}}</span></div>`;
                }}

                function buildPoligonoPopupHtml(props, fk, tituloCabecera) {{
                    const p = props || {{}};
                    const idVal = pickCampo(p, ['id']);
                    const fidVal = fk || pickCampo(p, ['fid']);
                    const cvegeoVal = pickCampo(p, ['CVEGEO', 'cvegeo']);
                    const cpVal = pickCampo(p, ['CP', 'cp']);
                    const fechaActVal = pickCampo(p, ['FECHA_ACT', 'fecha_act']);
                    const nomAsenVal = pickCampo(p, ['NOM_ASEN', 'nom_asen']);
                    const tipoVal = pickCampo(p, ['TIPO', 'tipo']);
                    const nombreComVal = pickCampo(p, ['NOMBRE_COM', 'nombre_com']);
                    const sectorVal = pickCampo(p, ['Sector', 'sector']);
                    const distritoVal = pickCampo(p, ['Distrito', 'distrito']);
                    const colAtlVal = pickCampo(p, ['Col_atl', 'col_atl', 'Colonia_ATL']);
                    const usuarioVal = pickCampo(p, ['USUARIO', 'usuario']);
                    const pobtotVal = pickCampo(p, ['POBTOT', 'pobtot']);
                    const vivtotVal = pickCampo(p, ['VIVTOT', 'vivtot']);
                    const vivtot2Val = pickCampo(p, ['VIVTOT_2', 'vivtot_2']);
                    const mrVal = pickCampo(p, ['MR', 'mr']);
                    const secComVal = pickCampo(p, ['Sector_comercial', 'sector_comercial', '_sector_txt']);
                    const ordenInstVal = pickCampo(p, ['Orden_inst', 'orden_inst']);
                    const medidoresVal = pickCampo(p, ['Medidores', 'medidores', '_med_db']);
                    const areaKm2Val = pickCampo(p, ['area_km2', 'AREA_KM2']);
                    const verticeVal = pickCampo(p, ['vertice', 'VERTEX']);
                    const instApiVal = p._med_instalados !== undefined ? p._med_instalados : 0;
                    const pctVal = p.porc_instalacion !== undefined ? p.porc_instalacion : 0;

                    return (
                        `<div class="pol-popup-grid">` +
                        `<div class="pol-popup-title">${{tituloCabecera}} (FID: ${{fidVal}})</div>` +
                        filaPopup('id', idVal) +
                        filaPopup('fid', fidVal) +
                        filaPopup('CVEGEO', cvegeoVal) +
                        filaPopup('CP', cpVal) +
                        filaPopup('FECHA_ACT', fechaActVal) +
                        filaPopup('NOM_ASEN', nomAsenVal) +
                        filaPopup('TIPO', tipoVal) +
                        filaPopup('NOMBRE_COM', nombreComVal) +
                        filaPopup('Sector', sectorVal) +
                        filaPopup('Distrito', distritoVal) +
                        filaPopup('Col_atl', colAtlVal) +
                        filaPopup('USUARIO', usuarioVal) +
                        filaPopup('POBTOT', pobtotVal) +
                        filaPopup('VIVTOT', vivtotVal) +
                        filaPopup('VIVTOT_2', vivtot2Val) +
                        filaPopup('MR', mrVal) +
                        filaPopup('Sector_comercial', secComVal) +
                        filaPopup('Orden_inst', ordenInstVal) +
                        filaPopup('Medidores', medidoresVal) +
                        filaPopup('area_km2', areaKm2Val) +
                        filaPopup('vertice', verticeVal) +
                        filaPopup('Instalados (API)', instApiVal) +
                        filaPopup('Avance', `${{pctVal}}%`) +
                        `</div>`
                    );
                }}

                if (polGeojson) {{
                    L.geoJSON(polGeojson, {{
                        renderer: canvasRenderer,
                        style: function(feat) {{
                            const idx = (feat.id !== undefined) ? Number(feat.id) : 0;
                            const colores = ["#22c55e", "#3b82f6", "#f59e0b", "#ec4899", "#8b5cf6", "#06b6d4", "#ef4444", "#84cc16", "#f97316", "#14b8a6"];
                            const col = colores[Math.abs(idx) % colores.length];
                            return {{
                                fillColor: col,
                                color: '{_theme_snap["pol_line"]}',
                                weight: 1.6,
                                fillOpacity: 0.24
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const fk = extraerFid(feat.properties);
                            const popHtml = buildPoligonoPopupHtml(feat.properties, fk, 'Polígono Instalación MR');
                            if (fk) {{
                                polLayerMap[fk] = layer;
                                polPopupMap[fk] = popHtml;
                            }}
                            layer.bindPopup(popHtml, {{ maxWidth: 310 }});
                            layer.on('click', function(e) {{
                                L.DomEvent.stopPropagation(e);
                                if (fk) togglePoligono(fk, e.latlng, false);
                            }});
                        }}
                    }}).addTo(fgPolMr);

                    L.geoJSON(polGeojson, {{
                        renderer: canvasRenderer,
                        style: function(feat) {{
                            const p = feat.properties || {{}};
                            return {{
                                fillColor: p._color_porc || '#e5534b',
                                color: '#1d4ed8',
                                weight: 1.8,
                                fillOpacity: 0.82
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const fk = extraerFid(feat.properties);
                            const popHtml = buildPoligonoPopupHtml(feat.properties, fk, 'Polígono Instalado');
                            layer.bindPopup(popHtml, {{ maxWidth: 310 }});
                            layer.on('click', function(e) {{
                                L.DomEvent.stopPropagation(e);
                                if (fk) togglePoligono(fk, e.latlng, true);
                            }});
                        }}
                    }}).addTo(fgPorcInst);
                }}

                poligonosData.forEach(function(p) {{
                    const grpExt = L.layerGroup();
                    const grpMiaa = L.layerGroup();
                    const grpLev = L.layerGroup();
                    const grpLotes = L.layerGroup();

                    (p.puntos || []).forEach(function(pt) {{
                        const colorEstado = pt.levantado ? '#16a34a' : '#ef4444';
                        const popupHtml =
                            `<div style="font-size:11px;line-height:1.4;color:{_theme_snap["popup_text"]};">` +
                            `<b>Información del Servicio</b><br>` +
                            `<b>Levantamiento:</b> <span style="color:${{colorEstado}};font-weight:700;">${{pt.estado_lev}}</span><br>` +
                            `<b>Nombre:</b> ${{pt.nombre}}<br>` +
                            `<b>Número de Predio:</b> ${{pt.predio}}<br>` +
                            `<b>Domicilio:</b> ${{pt.dom}}<br>` +
                            `<b>Colonia:</b> ${{pt.col}}<br>` +
                            `<b>Nivel:</b> ${{pt.niv}}<br>` +
                            `<b>Serie del Medidor:</b> ${{pt.ser}}<br>` +
                            `<b>Fecha de Instalación:</b> ${{pt.fec}}<br>` +
                            `<b>Lugar de Instalación:</b> ${{pt.lug}}` +
                            `</div>`;
                        const cm = L.circleMarker([pt.lat, pt.lon], {{
                            renderer: canvasRenderer,
                            radius: pt.levantado ? 3.5 : 4.5,
                            color: pt.color,
                            fillColor: pt.color,
                            fillOpacity: 0.92,
                            weight: pt.levantado ? 1 : 1.5
                        }}).bindPopup(popupHtml, {{ maxWidth: 280 }});
                        if (pt.ext) cm.addTo(grpExt);
                        else cm.addTo(grpMiaa);
                    }});

                    (p.levantamientos || []).forEach(function(lv) {{
                        const predV = lv.predio || 'N/D';
                        const serV = lv.serie || 'N/D';
                        const medIdV = lv.medidor_id || 'N/D';
                        const usuV = lv.usuario || 'N/D';
                        const fecV = lv.fecha || 'N/D';
                        const popLev =
                            `<div class="pol-popup-grid">` +
                            `<div class="pol-popup-title">Levantamiento (Predio_Viv: ${{predV}})</div>` +
                            filaPopup('Predio_Viv', predV) +
                            filaPopup('Serie', serV) +
                            filaPopup('medidorId', medIdV) +
                            filaPopup('Usuario', usuV) +
                            filaPopup('Fecha', fecV) +
                            `</div>`;
                        const cmLev = L.circleMarker([lv.lat, lv.lon], {{
                            renderer: canvasRenderer,
                            radius: 4,
                            color: '#059669',
                            fillColor: '#10b981',
                            fillOpacity: 0.92,
                            weight: 1.3
                        }}).bindPopup(popLev, {{ maxWidth: 290 }});
                        cmLev.addTo(grpLev);
                    }});

                    (p.lotes || []).forEach(function(lt) {{
                        const idLt = lt.id_lote || 'N/D';
                        const fidLt = lt.fid_lote || 'N/D';
                        const cveLt = lt.cve_cat || 'N/D';
                        const nomAsenLt = lt.nom_asen || 'N/D';
                        const tipoLt = lt.tipo || 'N/D';
                        const nomComLt = lt.nombre_com || 'N/D';
                        const secLt = lt.sector || 'N/D';
                        const distLt = lt.distrito || 'N/D';
                        const colLt = lt.colonia || 'N/D';
                        const mrLt = lt.mr || 'N/D';
                        const secComLt = lt.sector_com || 'N/D';
                        const ordenLt = lt.orden_inst || 'N/D';
                        const popLt =
                            `<div class="pol-popup-grid">` +
                            `<div class="pol-popup-title">Lote (Sector_comercial: ${{secComLt}})</div>` +
                            filaPopup('id', idLt) +
                            filaPopup('fid', fidLt) +
                            filaPopup('CVE_CAT_OR', cveLt) +
                            filaPopup('NOM_ASEN', nomAsenLt) +
                            filaPopup('TIPO', tipoLt) +
                            filaPopup('NOMBRE_COM', nomComLt) +
                            filaPopup('Sector', secLt) +
                            filaPopup('Distrito', distLt) +
                            filaPopup('Col_atl', colLt) +
                            filaPopup('MR', mrLt) +
                            filaPopup('Sector_comercial', secComLt) +
                            filaPopup('Orden_inst', ordenLt) +
                            `</div>`;
                        const cmLt = L.circleMarker([lt.lat, lt.lon], {{
                            renderer: canvasRenderer,
                            radius: 5,
                            color: '#0369a1',
                            fillColor: '#00e5ff',
                            fillOpacity: 0.96,
                            weight: 1.6
                        }}).bindPopup(popLt, {{ maxWidth: 290 }});
                        cmLt.addTo(grpLotes);
                    }});

                    ptsExtLayerMap[p.fid] = grpExt;
                    ptsMiaaLayerMap[p.fid] = grpMiaa;
                    ptsLevLayerMap[p.fid] = grpLev;
                    lotesLayerMap[p.fid] = grpLotes;

                    const icon = L.divIcon({{
                        className: '',
                        html: `<div id="badge_${{p.fid}}" class="pol-badge-circle">${{p.badge}}</div>`,
                        iconSize: [0, 0],
                        iconAnchor: [0, 0]
                    }});

                    const mk = L.marker([p.lat, p.lon], {{ icon: icon, zIndexOffset: 500 }}).addTo(fgBadges);
                    mk.on('click', function(e) {{
                        L.DomEvent.stopPropagation(e);
                        togglePoligono(p.fid, null, false);
                    }});
                }});

                setTimeout(function() {{
                    poligonosData.forEach(function(p) {{
                        const el = document.getElementById('badge_' + p.fid);
                        if (el) badgeElMap[p.fid] = el;
                    }});
                }}, 50);

                function renderPuntosActivos(fid) {{
                    fgExtActivo.clearLayers();
                    fgMiaaActivo.clearLayers();
                    fgLevActivo.clearLayers();
                    fgLotesActivo.clearLayers();
                    if (!fid) return;
                    if (ptsExtLayerMap[fid]) {{
                        ptsExtLayerMap[fid].eachLayer(function(l) {{ fgExtActivo.addLayer(l); }});
                    }}
                    if (ptsMiaaLayerMap[fid]) {{
                        ptsMiaaLayerMap[fid].eachLayer(function(l) {{ fgMiaaActivo.addLayer(l); }});
                    }}
                    if (ptsLevLayerMap[fid]) {{
                        ptsLevLayerMap[fid].eachLayer(function(l) {{ fgLevActivo.addLayer(l); }});
                    }}
                    if (lotesLayerMap[fid]) {{
                        lotesLayerMap[fid].eachLayer(function(l) {{ fgLotesActivo.addLayer(l); }});
                    }}
                }}

                function mostrarTodosPuntos() {{
                    if (activoFid) {{
                        if (badgeElMap[activoFid]) badgeElMap[activoFid].classList.remove('pol-badge-active');
                        if (polLayerMap[activoFid]) polLayerMap[activoFid].setStyle({{ weight: 1.6, fillOpacity: 0.24 }});
                        activoFid = null;
                    }}
                    fgExtActivo.clearLayers();
                    fgMiaaActivo.clearLayers();
                    fgLevActivo.clearLayers();
                    fgLotesActivo.clearLayers();
                    poligonosData.forEach(function(p) {{
                        if (ptsExtLayerMap[p.fid]) {{
                            ptsExtLayerMap[p.fid].eachLayer(function(l) {{ fgExtActivo.addLayer(l); }});
                        }}
                        if (ptsMiaaLayerMap[p.fid]) {{
                            ptsMiaaLayerMap[p.fid].eachLayer(function(l) {{ fgMiaaActivo.addLayer(l); }});
                        }}
                        if (ptsLevLayerMap[p.fid]) {{
                            ptsLevLayerMap[p.fid].eachLayer(function(l) {{ fgLevActivo.addLayer(l); }});
                        }}
                    }});
                    document.getElementById('btnResetPts').style.display = 'block';
                }}

                function togglePoligono(fid, latlngPos, openPopupManual) {{
                    if (activoFid) {{
                        if (badgeElMap[activoFid]) badgeElMap[activoFid].classList.remove('pol-badge-active');
                        if (polLayerMap[activoFid]) {{
                            polLayerMap[activoFid].setStyle({{ weight: 1.6, fillOpacity: 0.24 }});
                            polLayerMap[activoFid].closePopup();
                        }}
                    }}

                    if (!fid || activoFid === fid) {{
                        activoFid = null;
                        renderPuntosActivos(null);
                        map.closePopup();
                        document.getElementById('btnResetPts').style.display = 'none';
                        return;
                    }}

                    activoFid = fid;
                    renderPuntosActivos(fid);
                    if (badgeElMap[fid]) badgeElMap[fid].classList.add('pol-badge-active');
                    if (polLayerMap[fid]) {{
                        polLayerMap[fid].setStyle({{ weight: 3, fillOpacity: 0.42 }});
                        if (polPopupMap[fid] && latlngPos) {{
                            if (openPopupManual) {{
                                L.popup({{ maxWidth: 310 }})
                                    .setLatLng(latlngPos)
                                    .setContent(polPopupMap[fid])
                                    .openOn(map);
                            }} else {{
                                polLayerMap[fid].openPopup(latlngPos);
                            }}
                        }}
                    }}
                    document.getElementById('btnResetPts').style.display = 'block';
                }}

                L.control.layers(
                    {{
                        "OpenStreetMap": baseOsm,
                        "Modo Oscuro (CARTO)": baseDark,
                        "Satélite con Calles": baseSat,
                        "Vista Clara": baseLight
                    }},
                    {{
                        "Polígonos Instalación MR": fgPolMr,
                        "Porcentaje de Instalación": fgPorcInst,
                        "Polígonos de Colonias": fgColonias,
                        "Levantamientos": fgLevActivo,
                        "Lotes": fgLotesActivo,
                        "Conteo por Polígono": fgBadges,
                        "Instalaciones Externo": fgExtActivo,
                        "Instalaciones MIAA": fgMiaaActivo
                    }},
                    {{ position: 'topleft' }}
                ).addTo(map);
            </script>
        </body>
        </html>
        """

        if not df_sub.empty and "tipo_instalacion_nombre" in df_sub.columns:
            df_t_cnt = df_sub["tipo_instalacion_nombre"].value_counts()
            tipo_labels = df_t_cnt.index.tolist()
            tipo_vals = df_t_cnt.values.tolist()

            up_t = df_sub["tipo_instalacion_nombre"].astype(str).str.upper()
            cnt_cuad = int(up_t.str.contains("CUADRO", na=False).sum())
            cnt_reg = int(up_t.str.contains("REGISTRO", na=False).sum())
        else:
            tipo_labels, tipo_vals = ["Sin Datos"], [0]
            cnt_cuad, cnt_reg = 0, 0

        if not df_sub.empty and "fecha_dt" in df_sub.columns and not df_sub["fecha_dt"].isna().all():
            per_s = df_sub["fecha_dt"].dropna().dt.to_period("M").value_counts().sort_index()
            meses_es_m = {
                1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
                5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
                9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
            }
            mes_labels = [f"{meses_es_m[p.month]} {p.year}" for p in per_s.index]
            mes_vals = per_s.values.tolist()
        else:
            mes_labels, mes_vals = ["Sin datos"], [0]

        return {
            "tot_inst": tot_inst,
            "tot_ext": tot_ext,
            "tot_miaa": tot_miaa,
            "pct_av": pct_av,
            "sin_crd": sin_crd,
            "tot_anom": tot_anom,
            "df_ef": df_ef,
            "mapa_html": mapa_html,
            "tipo_labels": tipo_labels,
            "tipo_vals": tipo_vals,
            "cnt_cuad": cnt_cuad,
            "cnt_reg": cnt_reg,
            "mes_labels": mes_labels,
            "mes_vals": mes_vals,
        }

    def _hash_df_ligero(df_obj):
        if df_obj is None or getattr(df_obj, "empty", True):
            return "empty"
        idx_part = str(len(df_obj))
        try:
            h_val = pd.util.hash_pandas_object(df_obj.index, index=False).sum()
            return f"{idx_part}_{h_val}"
        except Exception:
            return f"{idx_part}_{id(df_obj)}"

    firma_df_str = _hash_df_ligero(df_filtrado)
    firma_metas_str = _hash_df_ligero(df_metas_filtrado)
    firma_mr_str = _hash_df_ligero(gdf_poligonos_mr)
    firma_col_str = _hash_df_ligero(gdf_colonias)
    firma_lev_str = _hash_df_ligero(gdf_levantamientos_src)
    firma_lotes_str = _hash_df_ligero(gdf_lotes_src)

    theme_snapshot = {
        "card_bg": THEME["card_bg"],
        "text": THEME["text"],
        "border": THEME["border"],
        "popup_bg": THEME["popup_bg"],
        "popup_text": THEME["popup_text"],
        "popup_border": THEME["popup_border"],
        "pol_line": THEME["pol_line"],
    }

    def _pintar_dashboard_unico(modo_sel):
        est = _precalcular_modo_dashboard(
            modo_sel,
            firma_df_str,
            firma_metas_str,
            firma_mr_str,
            firma_col_str,
            firma_lev_str,
            firma_lotes_str,
            ES_OSCURO,
            AZUL_TEXTO,
            meta_total,
            lat_centro,
            lon_centro,
            df_filtrado,
            df_metas_filtrado,
            gdf_poligonos_mr,
            gdf_colonias,
            gdf_levantamientos_src,
            gdf_lotes_src,
            theme_snapshot,
        )

        if modo_sel == "Miaa":
            df_vista_prin = (
                df_filtrado.iloc[~df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
                if not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns
                else df_filtrado
            )
        elif modo_sel == "Externo":
            df_vista_prin = (
                df_filtrado.iloc[df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
                if not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns
                else df_filtrado
            )
        else:
            df_vista_prin = df_filtrado

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        with k1:
            st.markdown(
                render_metric_card("Meta Total", f"{meta_total:,}", "fa-solid fa-bullseye", "#0284c7"),
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                render_metric_card("Instalados", f"{est['tot_inst']:,}", "fa-solid fa-circle-check", "#16a34a"),
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                render_metric_card("Instalados Externo", f"{est['tot_ext']:,}", "fa-solid fa-hard-hat", "#d97706"),
                unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                render_metric_card("Instalados MIAA", f"{est['tot_miaa']:,}", "fa-solid fa-building-user", "#9333ea"),
                unsafe_allow_html=True,
            )
        with k5:
            st.markdown(
                render_metric_card("% Avance", f"{est['pct_av']}%", "fa-solid fa-chart-pie", "#e11d48"),
                unsafe_allow_html=True,
            )
        with k6:
            st.markdown(
                render_metric_card("Sin Coordenadas", f"{est['sin_crd']:,}", "fa-solid fa-triangle-exclamation", "#64748b"),
                unsafe_allow_html=True,
            )

        st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)

        col_mapa_izq, col_grid_der = st.columns([1.5, 1.5], gap="medium")

        with col_mapa_izq:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Mapa de Instalaciones (Externo vs MIAA)</p>",
                    unsafe_allow_html=True,
                )
                _components_html(est["mapa_html"], height=540, scrolling=False)

        with col_grid_der:
            fila_sup_1, fila_sup_2 = st.columns([1.15, 0.85], gap="medium")

            with fila_sup_1:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title'>Distribución por Tipo de Instalación</p>",
                        unsafe_allow_html=True,
                    )
                    colores_pie = [AZUL_TEXTO, "#22c55e", "#f59e0b", "#d400ff", "#f43f5e", "#94a3b8"]
                    fig_pie = go.Figure(
                        go.Pie(
                            labels=est["tipo_labels"],
                            values=est["tipo_vals"],
                            hole=0.5,
                            domain=dict(x=[0.0, 0.62], y=[0.04, 0.96]),
                            textinfo="value+percent",
                            texttemplate="%{value} (%{percent})",
                            textposition="outside",
                            textfont=dict(color=THEME["plotly_font"], size=8.5),
                            marker=dict(colors=colores_pie),
                            hovertemplate=(
                                "<b>%{label}</b><br>Cantidad: %{value:,}<br>Porcentaje: %{percent}<extra></extra>"
                            ),
                        )
                    )
                    aplicar_estilo_plotly(
                        fig_pie,
                        margin=dict(t=14, b=14, l=8, r=125),
                        height=215,
                        showlegend=True,
                        legend=dict(
                            orientation="v",
                            yanchor="middle",
                            y=0.5,
                            xanchor="left",
                            x=1.02,
                            font=dict(size=8.5, color=THEME["plotly_font"]),
                        ),
                    )
                    st.plotly_chart(
                        fig_pie,
                        use_container_width=True,
                        key=f"dash_prin_tipo_inst_pie_{modo_sel}_{THEME['modo']}",
                    )

            with fila_sup_2:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title'>Cuadro vs Registro</p>",
                        unsafe_allow_html=True,
                    )
                    cnt_cuadro = est["cnt_cuad"]
                    cnt_reg = est["cnt_reg"]
                    tot_cr = cnt_cuadro + cnt_reg

                    if tot_cr > 0:
                        txt_centro = (
                            f"{tot_cr/1000:.1f} mil".replace(".", ",")
                            if tot_cr >= 1000
                            else f"{tot_cr:,}"
                        )
                        fig_cr = go.Figure(
                            go.Pie(
                                labels=["CUADRO", "REGISTRO"],
                                values=[cnt_cuadro, cnt_reg],
                                hole=0.6,
                                domain=dict(x=[0.08, 0.92], y=[0.12, 0.92]),
                                textinfo="value+percent",
                                textfont=dict(color=THEME["plotly_font"], size=9),
                                marker=dict(
                                    colors=[
                                        AZUL_TEXTO,
                                        "#f43f5e" if ES_OSCURO else "#db2777",
                                    ]
                                ),
                            )
                        )
                        aplicar_estilo_plotly(
                            fig_cr,
                            annotations=[
                                dict(
                                    text=txt_centro,
                                    x=0.5,
                                    y=0.52,
                                    font_size=13,
                                    font_color=THEME["plotly_font"],
                                    font_weight="bold",
                                    showarrow=False,
                                )
                            ],
                            margin=dict(t=4, b=4, l=4, r=4),
                            height=215,
                            showlegend=True,
                            legend=dict(
                                orientation="h",
                                yanchor="bottom",
                                y=-0.16,
                                xanchor="center",
                                x=0.5,
                                font=dict(size=8.5, color=THEME["plotly_font"]),
                            ),
                        )
                    else:
                        fig_cr = go.Figure(go.Pie(labels=["Sin Datos"], values=[0], hole=0.6))
                        aplicar_estilo_plotly(fig_cr, margin=dict(t=4, b=4, l=4, r=4), height=215)

                    st.plotly_chart(
                        fig_cr,
                        use_container_width=True,
                        key=f"dash_prin_cuadro_vs_reg_{modo_sel}_{THEME['modo']}",
                    )

            fila_inf_1, fila_inf_2 = st.columns([1.15, 0.85], gap="medium")

            with fila_inf_1:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title'>Instalaciones por Mes</p>",
                        unsafe_allow_html=True,
                    )
                    mes_lbls = est["mes_labels"]
                    mes_vls = est["mes_vals"]
                    colores_barras = [THEME["bar_even"], THEME["bar_odd"]] * ((len(mes_lbls) // 2) + 1)
                    max_cant = max(mes_vls) if mes_vls else 10

                    fig_mes_h = px.bar(
                        x=mes_vls,
                        y=mes_lbls,
                        orientation="h",
                        text=mes_vls,
                        color=mes_lbls,
                        color_discrete_sequence=colores_barras,
                    )
                    fig_mes_h.update_traces(
                        textposition="outside",
                        textfont_size=9.5,
                        textfont_color=THEME["plotly_font"],
                    )
                    aplicar_estilo_plotly(
                        fig_mes_h,
                        margin=dict(t=4, b=4, l=5, r=42),
                        height=215,
                        xaxis=dict(
                            showgrid=False,
                            showticklabels=False,
                            title=None,
                            range=[0, max_cant * 1.25 if max_cant > 0 else 10],
                        ),
                        yaxis=dict(
                            showgrid=False,
                            title=None,
                            tickfont=dict(size=9.5, color=THEME["plotly_font"]),
                            categoryorder="array",
                            categoryarray=mes_lbls,
                        ),
                        showlegend=False,
                    )
                    st.plotly_chart(
                        fig_mes_h,
                        use_container_width=True,
                        key=f"dash_prin_instalaciones_mes_{modo_sel}_{THEME['modo']}",
                    )

            with fila_inf_2:
                with st.container(border=True):
                    st.markdown(
                        "<p class='section-title' style='margin-bottom:6px;'>Total de Anomalías</p>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f'<div style="display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; height: 215px;">'
                        f'<div style="font-size: 34px; color: #e11d48;"><i class="fa-solid fa-triangle-exclamation"></i></div>'
                        f'<div style="font-size: 30px; font-weight: bold; color: {THEME["text"]};">{est["tot_anom"]:,}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            render_grafico_barras_calendario(
                df_vista_prin,
                col_fecha_dt="fecha_dt",
                col_valor=None,
                titulo="Instalaciones por Día",
                key_prefix=f"dash_prin_cal_{modo_sel}",
                height=230,
            )

        st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                "<p class='section-title'>Eficiencia por Colonia y Polígono</p>",
                unsafe_allow_html=True,
            )
            df_ef_show = est["df_ef"]
            if not df_ef_show.empty:
                st.dataframe(
                    df_ef_show, use_container_width=True, hide_index=True, height=330
                )
            else:
                st.info("No se encontraron datos para los polígonos seleccionados.")

    if hasattr(st, "fragment"):
        @st.fragment
        def _fragmento_principal(modo_actual):
            _pintar_dashboard_unico(modo_actual)

        _fragmento_principal(filtro_personal_prin)
    else:
        _pintar_dashboard_unico(filtro_personal_prin)


# ------------------------------------------------------------------------------
# SECCIÓN 8.5 PESTAÑA: MAPA POLÍGONOS
# ------------------------------------------------------------------------------
with tab_mapa_poligonos:
    import re as _re_pol
    from streamlit.components.v1 import html as _components_html_pol

    st.markdown(
        "<p class='section-title-xl'>🗺️ Mapa de Polígonos de Instalación</p>",
        unsafe_allow_html=True,
    )

    if poligonos_procesados and fids_disponibles:
        if filtro_personal_prin == "Miaa" and not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns:
            df_pol_base = df_filtrado.iloc[~df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
        elif filtro_personal_prin == "Externo" and not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns:
            df_pol_base = df_filtrado.iloc[df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
        else:
            df_pol_base = df_filtrado

        df_pol_coords = (
            df_pol_base.dropna(subset=["latitud", "longitud"])[["latitud", "longitud"]].copy()
            if not df_pol_base.empty and "latitud" in df_pol_base.columns and "longitud" in df_pol_base.columns
            else pd.DataFrame(columns=["latitud", "longitud"])
        )

        def _color_semaforo_pol(pct_val: float, oscuro_flag: bool) -> str:
            if pct_val >= 70.0:
                return "#22c55e" if oscuro_flag else "#16a34a"
            if pct_val < 40.0:
                return "#ef4444" if oscuro_flag else "#dc2626"
            return "#eab308" if oscuro_flag else "#ca8a04"

        def _clave_orden_sector(sec_str: str):
            s_clean = str(sec_str).strip()
            nums = _re_pol.findall(r"\d+", s_clean)
            if nums:
                return (0, int(nums[0]), s_clean)
            return (1, 999999, s_clean)

        @st.cache_data(show_spinner=False)
        def _preparar_datos_mapa_poligonos(
            firma_pol,
            firma_mr_p,
            es_oscuro_p,
            _df_pol_coords,
            _gdf_mr_src,
        ):
            conteo_pts = {}
            resumen_sec = []
            m_lat_p, m_lon_p = 21.8853, -102.2916

            if _gdf_mr_src is None or _gdf_mr_src.empty:
                return "null", resumen_sec, m_lat_p, m_lon_p

            gdf_mr_t = _gdf_mr_src.copy()

            def _fid_norm_t(row_obj):
                raw_id = row_obj.get("fid") if "fid" in row_obj.index else None
                if raw_id is None or str(raw_id).strip() == "":
                    raw_id = row_obj.get("id") if "id" in row_obj.index else None
                if raw_id is None or str(raw_id).strip() == "":
                    return str(row_obj.name)
                s_id = str(raw_id).strip()
                try:
                    return str(int(float(s_id)))
                except Exception:
                    return s_id

            gdf_mr_t["_fid_key"] = [_fid_norm_t(r) for _, r in gdf_mr_t.iterrows()]

            if _df_pol_coords is not None and not _df_pol_coords.empty:
                gdf_pts_t = gpd.GeoDataFrame(
                    _df_pol_coords,
                    geometry=gpd.points_from_xy(
                        _df_pol_coords["longitud"].to_numpy(dtype=np.float64),
                        _df_pol_coords["latitud"].to_numpy(dtype=np.float64),
                    ),
                    crs="EPSG:4326",
                )
                joined_t = gpd.sjoin(
                    gdf_pts_t,
                    gdf_mr_t[["_fid_key", "geometry"]],
                    how="inner",
                    predicate="within",
                )
                if not joined_t.empty:
                    for fk, grp in joined_t.groupby("_fid_key"):
                        conteo_pts[str(fk)] = int(grp.index.nunique())

            meta_por_fid_t = {}
            inst_por_fid_t = {}
            sector_por_fid_t = {}

            for _, r_p in gdf_mr_t.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(conteo_pts.get(fk_p, 0))
                inst_por_fid_t[fk_p] = max(inst_por_fid_t.get(fk_p, 0), cant_p)

                val_med = r_p["Medidores"] if "Medidores" in r_p.index else 0
                try:
                    num_med = int(round(float(val_med))) if pd.notna(val_med) else 0
                except Exception:
                    num_med = 0
                meta_por_fid_t[fk_p] = max(meta_por_fid_t.get(fk_p, 0), num_med)

                sec_raw = r_p["Sector_comercial"] if "Sector_comercial" in r_p.index else None
                sector_por_fid_t[fk_p] = (
                    _limpiar_sector(sec_raw)
                    if pd.notna(sec_raw) and str(sec_raw).strip()
                    else "N/D"
                )

            sector_agg_t = {}
            for fk_p, sec_nom in sector_por_fid_t.items():
                if sec_nom not in sector_agg_t:
                    sector_agg_t[sec_nom] = {"sector": sec_nom, "db": 0, "inst": 0}
                sector_agg_t[sec_nom]["db"] += int(meta_por_fid_t.get(fk_p, 0))
                sector_agg_t[sec_nom]["inst"] += int(inst_por_fid_t.get(fk_p, 0))

            color_por_sector_t = {}
            pct_por_sector_t = {}
            for sec_k, vals_s in sector_agg_t.items():
                db_tot = int(vals_s["db"])
                inst_tot = int(vals_s["inst"])
                pct_s = round((inst_tot / db_tot) * 100.0, 1) if db_tot > 0 else 0.0
                dot_col = _color_semaforo_pol(pct_s, es_oscuro_p)
                color_por_sector_t[sec_k] = dot_col
                pct_por_sector_t[sec_k] = pct_s
                resumen_sec.append({
                    "sector": sec_k,
                    "db": db_tot,
                    "inst": inst_tot,
                    "pct": pct_s,
                    "color": dot_col,
                })

            resumen_sec.sort(key=lambda x: _clave_orden_sector(x["sector"]))

            inst_lista_t = []
            porc_lista_t = []
            color_pol_lista_t = []
            for _, r_p in gdf_mr_t.iterrows():
                fk_p = str(r_p["_fid_key"])
                sec_p = sector_por_fid_t.get(fk_p, "N/D")
                cant_p = int(conteo_pts.get(fk_p, 0))
                meta_p = int(meta_por_fid_t.get(fk_p, 0))
                pct_p = (
                    pct_por_sector_t.get(sec_p)
                    if sec_p in pct_por_sector_t
                    else (round((cant_p / meta_p) * 100.0, 1) if meta_p > 0 else 0.0)
                )
                col_p = color_por_sector_t.get(sec_p, _color_semaforo_pol(pct_p, es_oscuro_p))
                inst_lista_t.append(cant_p)
                porc_lista_t.append(pct_p)
                color_pol_lista_t.append(col_p)

            gdf_mr_t["instalados_api"] = inst_lista_t
            gdf_mr_t["porc_instalacion"] = porc_lista_t
            gdf_mr_t["color_avance"] = color_pol_lista_t
            geojson_out = gdf_mr_t.drop(columns=["_fid_key", "geom"], errors="ignore").to_json()
            return geojson_out, resumen_sec, m_lat_p, m_lon_p

        firma_pol_str = f"{len(df_pol_coords)}_{filtro_personal_prin}_{fecha_inicio}_{fecha_fin}"
        firma_mr_pol_str = f"{len(gdf_poligonos_mr) if gdf_poligonos_mr is not None else 0}"
        pol_geojson_str, resumen_sec_tab, m_lat_pol, m_lon_pol = _preparar_datos_mapa_poligonos(
            firma_pol_str,
            firma_mr_pol_str,
            ES_OSCURO,
            df_pol_coords,
            gdf_poligonos_mr,
        )

        api_key_pol = "cb1_26ji_1_864817f3cb73c0bdbe0daccd"
        tile_osm_pol = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        tile_dark_pol = f"https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}.png?key={api_key_pol}"
        tile_sat_pol = "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}"
        tile_light_pol = f"https://{{s}}.basemaps.cartocdn.com/rastertiles/light_all/{{z}}/{{x}}/{{y}}.png?key={api_key_pol}"

        mapa_pol_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body {{
                    margin: 0; padding: 0; width: 100%; height: 100%;
                    background: {THEME["card_bg"]};
                }}
                #map_pol_tab {{
                    width: 100%; height: 100%;
                    background: {THEME["card_bg"]};
                }}
                .leaflet-control-attribution {{ display: none !important; }}
                .btn-fullscreen-map {{
                    position: absolute;
                    top: 10px;
                    right: 10px;
                    z-index: 100000;
                    width: 32px;
                    height: 32px;
                    background: {THEME["card_bg"]};
                    color: {THEME["text"]};
                    border: 1px solid {THEME["border"]};
                    border-radius: 6px;
                    font-family: sans-serif;
                    font-size: 15px;
                    font-weight: 700;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                }}
                .leaflet-popup-content-wrapper, .leaflet-popup-tip {{
                    background-color: {THEME["popup_bg"]} !important;
                    color: {THEME["popup_text"]} !important;
                    border: 1px solid {THEME["popup_border"]} !important;
                }}
            </style>
        </head>
        <body>
            <div id="map_pol_tab"></div>
            <button id="btnFsMapPol" class="btn-fullscreen-map" title="Pantalla completa" onclick="toggleFullscreenMapPol()">⛶</button>
            <script>
                const canvasPol = L.canvas({{ padding: 0.5 }});
                const mapPol = L.map('map_pol_tab', {{ renderer: canvasPol }}).setView([{m_lat_pol}, {m_lon_pol}], 12);

                const baseOsmPol = L.tileLayer('{tile_osm_pol}', {{ maxZoom: 19 }});
                const baseDarkPol = L.tileLayer('{tile_dark_pol}', {{ subdomains: 'abcd', maxZoom: 20 }});
                const baseSatPol = L.tileLayer('{tile_sat_pol}', {{ maxZoom: 20 }});
                const baseLightPol = L.tileLayer('{tile_light_pol}', {{ subdomains: 'abcd', maxZoom: 20 }});

                ({ "false" if ES_OSCURO else "true" }) ? baseOsmPol.addTo(mapPol) : baseDarkPol.addTo(mapPol);

                let isFsPol = false;
                let savedIframeStylePol = null;

                function findOwnIframePol() {{
                    try {{
                        const iframes = window.parent.document.querySelectorAll('iframe');
                        for (const ifr of iframes) {{
                            if (ifr.contentWindow === window) return ifr;
                        }}
                    }} catch (e) {{}}
                    return null;
                }}

                function applyFallbackExpandPol(expand) {{
                    const ifr = findOwnIframePol();
                    if (!ifr) return;
                    if (expand) {{
                        if (!savedIframeStylePol) {{
                            savedIframeStylePol = {{
                                position: ifr.style.position,
                                top: ifr.style.top,
                                left: ifr.style.left,
                                width: ifr.style.width,
                                height: ifr.style.height,
                                zIndex: ifr.style.zIndex,
                                background: ifr.style.background
                            }};
                        }}
                        ifr.style.position = 'fixed';
                        ifr.style.top = '0px';
                        ifr.style.left = '0px';
                        ifr.style.width = '100vw';
                        ifr.style.height = '100vh';
                        ifr.style.zIndex = '999999';
                        ifr.style.background = '{THEME["card_bg"]}';
                    }} else if (savedIframeStylePol) {{
                        ifr.style.position = savedIframeStylePol.position;
                        ifr.style.top = savedIframeStylePol.top;
                        ifr.style.left = savedIframeStylePol.left;
                        ifr.style.width = savedIframeStylePol.width;
                        ifr.style.height = savedIframeStylePol.height;
                        ifr.style.zIndex = savedIframeStylePol.zIndex;
                        ifr.style.background = savedIframeStylePol.background;
                    }}
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 120);
                }}

                function toggleFullscreenMapPol() {{
                    const ifr = findOwnIframePol();
                    const targetEl = ifr || document.documentElement;
                    const fsDoc = (ifr && ifr.ownerDocument) ? ifr.ownerDocument : document;
                    const currentFs = fsDoc.fullscreenElement || fsDoc.webkitFullscreenElement || document.fullscreenElement || document.webkitFullscreenElement;

                    if (!currentFs && !isFsPol) {{
                        const req = targetEl.requestFullscreen || targetEl.webkitRequestFullscreen || document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
                        if (req) {{
                            Promise.resolve(req.call(targetEl)).catch(function() {{
                                isFsPol = true;
                                applyFallbackExpandPol(true);
                            }});
                        }} else {{
                            isFsPol = true;
                            applyFallbackExpandPol(true);
                        }}
                        document.getElementById('btnFsMapPol').innerHTML = '✕';
                    }} else {{
                        const exitReq = fsDoc.exitFullscreen || fsDoc.webkitExitFullscreen || document.exitFullscreen || document.webkitExitFullscreen;
                        if (currentFs && exitReq) {{
                            Promise.resolve(exitReq.call(fsDoc)).catch(function() {{}});
                        }}
                        isFsPol = false;
                        applyFallbackExpandPol(false);
                        document.getElementById('btnFsMapPol').innerHTML = '⛶';
                    }}
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 150);
                }}

                document.addEventListener('fullscreenchange', function() {{
                    const active = !!(document.fullscreenElement || isFsPol);
                    document.getElementById('btnFsMapPol').innerHTML = active ? '✕' : '⛶';
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 120);
                }});

                const polGeojsonTab = {pol_geojson_str};

                if (polGeojsonTab) {{
                    const polLayer = L.geoJSON(polGeojsonTab, {{
                        renderer: canvasPol,
                        style: function(feat) {{
                            const pr = feat.properties || {{}};
                            const pctVal = Number(pr.porc_instalacion ?? 0);
                            const fallbackCol = pctVal >= 70.0 ? '#16a34a' : (pctVal < 40.0 ? '#dc2626' : '#ca8a04');
                            const col = pr.color_avance || fallbackCol;
                            return {{
                                fillColor: col,
                                color: '#2563eb',
                                weight: 1.8,
                                fillOpacity: 0.45
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const pr = feat.properties || {{}};
                            const instVal = Number(pr.instalados_api ?? 0).toLocaleString();
                            const metaVal = Number(pr.Medidores ?? 0).toLocaleString();
                            const popPol =
                                `<div style="font-size:12px;line-height:1.5;color:{THEME["popup_text"]};">` +
                                `<b>Polígono FID:</b> ${{pr.fid ?? pr.id ?? 'N/D'}}<br>` +
                                `<b>Sector Comercial:</b> ${{pr.Sector_comercial ?? 'N/D'}}<br>` +
                                `<b>Colonia:</b> ${{pr.Col_atl ?? pr.NOM_ASEN ?? 'N/D'}}<br>` +
                                `<b>Meta (BD):</b> ${{metaVal}}<br>` +
                                `<b>Instalados (API):</b> ${{instVal}}<br>` +
                                `<b>Avance:</b> ${{pr.porc_instalacion ?? 0}}%` +
                                `</div>`;
                            layer.bindPopup(popPol, {{ maxWidth: 280 }});
                        }}
                    }}).addTo(mapPol);

                    const validBounds = [];
                    polLayer.eachLayer(function(lyr) {{
                        if (lyr.getBounds && lyr.getBounds().isValid()) {{
                            const b = lyr.getBounds();
                            const c = b.getCenter();
                            if (c.lat >= 21.70 && c.lat <= 22.05 && c.lng >= -102.45 && c.lng <= -102.10) {{
                                validBounds.push(b);
                            }}
                        }}
                    }});

                    if (validBounds.length > 0) {{
                        let merged = validBounds[0];
                        for (let i = 1; i < validBounds.length; i++) {{
                            merged.extend(validBounds[i]);
                        }}
                        mapPol.fitBounds(merged, {{ padding: [20, 20], maxZoom: 13 }});
                    }} else {{
                        mapPol.setView([{m_lat_pol}, {m_lon_pol}], 12);
                    }}
                }}

                L.control.layers(
                    {{
                        "OpenStreetMap": baseOsmPol,
                        "Modo Oscuro (CARTO)": baseDarkPol,
                        "Satélite con Calles": baseSatPol,
                        "Vista Clara": baseLightPol
                    }},
                    {{}},
                    {{ position: 'topleft' }}
                ).addTo(mapPol);
            </script>
        </body>
        </html>
        """

        col_res_pol_tab, col_map_pol_tab = st.columns([1.05, 1.85])

        with col_res_pol_tab:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title' style='font-size:18px;font-weight:800;margin-bottom:8px;'>Resumen por Sector</p>",
                    unsafe_allow_html=True,
                )
                if resumen_sec_tab:
                    filas_pol_html = []
                    for item_s in resumen_sec_tab:
                        pct_val = float(item_s["pct"])
                        pct_bar = min(max(pct_val, 0.0), 100.0)
                        col_b = item_s["color"]
                        filas_pol_html.append(
                            f'<div style="display:grid; grid-template-columns: 0.9fr 1fr 1fr 1.15fr; align-items:center; gap:6px; padding:10px 6px; border-bottom:1px solid {THEME["border"]}; font-size:13.5px;">'
                            f'<div style="display:flex; align-items:center; gap:8px; font-weight:700; font-size:14px; color:{THEME["text"]};">'
                            f'<span style="width:10px; height:10px; border-radius:50%; background:{col_b}; display:inline-block; flex-shrink:0;"></span>'
                            f'<span>{item_s["sector"]}</span>'
                            f'</div>'
                            f'<div style="text-align:center; font-size:13.5px; color:{THEME["text"]}; opacity:0.9;">{item_s["db"]:,}</div>'
                            f'<div style="text-align:center; font-size:14px; font-weight:700; color:{THEME["text"]};">{item_s["inst"]:,}</div>'
                            f'<div style="text-align:right;">'
                            f'<div style="font-weight:700; color:{THEME["text"]}; font-size:13px; margin-bottom:3px;">{pct_val:.1f}%</div>'
                            f'<div style="width:100%; height:7px; border-radius:999px; background:rgba(148,163,184,0.25); overflow:hidden;">'
                            f'<div style="width:{pct_bar}%; height:100%; border-radius:999px; background:{col_b};"></div>'
                            f'</div>'
                            f'</div>'
                            f'</div>'
                        )
                    tabla_sec_pol_html = (
                        f'<div style="display:grid; grid-template-columns: 0.9fr 1fr 1fr 1.15fr; gap:6px; padding:8px 6px 10px 6px; border-bottom:1px solid {THEME["border"]}; font-size:13px; font-weight:700; color:{THEME["text"]}; opacity:0.9;">'
                        f'<div>Sector</div>'
                        f'<div style="text-align:center;">Medidores (BD)</div>'
                        f'<div style="text-align:center;">Instalados (API)</div>'
                        f'<div style="text-align:right;">Avance</div>'
                        f'</div>'
                        f'<div style="max-height:610px; overflow-y:auto; padding-right:2px;">'
                        f'{"".join(filas_pol_html)}'
                        f'</div>'
                    )
                    st.markdown(tabla_sec_pol_html, unsafe_allow_html=True)
                else:
                    st.info("No hay información de sectores disponible.")

        with col_map_pol_tab:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Mapa de Instalaciones (Externo vs MIAA)</p>",
                    unsafe_allow_html=True,
                )
                _components_html_pol(mapa_pol_html, height=650, scrolling=False)
    else:
        st.info("No hay polígonos disponibles para mostrar en el mapa.")

        
# ------------------------------------------------------------------------------
# SECCIÓN 8.5 PESTAÑA: MAPA POLÍGONOS
# ------------------------------------------------------------------------------
with tab_mapa_poligonos:
    import re as _re_pol
    from streamlit.components.v1 import html as _components_html_pol

    st.markdown(
        "<p class='section-title-xl'>🗺️ Mapa de Polígonos de Instalación</p>",
        unsafe_allow_html=True,
    )

    if poligonos_procesados and fids_disponibles:
        if filtro_personal_prin == "Miaa" and not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns:
            df_pol_base = df_filtrado.iloc[~df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
        elif filtro_personal_prin == "Externo" and not df_filtrado.empty and "usuarioExterno" in df_filtrado.columns:
            df_pol_base = df_filtrado.iloc[df_filtrado["usuarioExterno"].to_numpy(dtype=bool)]
        else:
            df_pol_base = df_filtrado

        df_pol_coords = (
            df_pol_base.dropna(subset=["latitud", "longitud"])[["latitud", "longitud"]].copy()
            if not df_pol_base.empty and "latitud" in df_pol_base.columns and "longitud" in df_pol_base.columns
            else pd.DataFrame(columns=["latitud", "longitud"])
        )

        def _color_semaforo_pol(pct_val: float, oscuro_flag: bool) -> str:
            if pct_val >= 70.0:
                return "#22c55e" if oscuro_flag else "#16a34a"
            if pct_val < 40.0:
                return "#ef4444" if oscuro_flag else "#dc2626"
            return "#eab308" if oscuro_flag else "#ca8a04"

        def _clave_orden_sector(sec_str: str):
            s_clean = str(sec_str).strip()
            nums = _re_pol.findall(r"\d+", s_clean)
            if nums:
                return (0, int(nums[0]), s_clean)
            return (1, 999999, s_clean)

        @st.cache_data(show_spinner=False)
        def _preparar_datos_mapa_poligonos(
            firma_pol,
            firma_mr_p,
            es_oscuro_p,
            _df_pol_coords,
            _gdf_mr_src,
        ):
            conteo_pts = {}
            resumen_sec = []
            m_lat_p, m_lon_p = 21.8853, -102.2916

            if _gdf_mr_src is None or _gdf_mr_src.empty:
                return "null", resumen_sec, m_lat_p, m_lon_p

            gdf_mr_t = _gdf_mr_src.copy()

            def _fid_norm_t(row_obj):
                raw_id = row_obj.get("fid") if "fid" in row_obj.index else None
                if raw_id is None or str(raw_id).strip() == "":
                    raw_id = row_obj.get("id") if "id" in row_obj.index else None
                if raw_id is None or str(raw_id).strip() == "":
                    return str(row_obj.name)
                s_id = str(raw_id).strip()
                try:
                    return str(int(float(s_id)))
                except Exception:
                    return s_id

            gdf_mr_t["_fid_key"] = [_fid_norm_t(r) for _, r in gdf_mr_t.iterrows()]

            if _df_pol_coords is not None and not _df_pol_coords.empty:
                gdf_pts_t = gpd.GeoDataFrame(
                    _df_pol_coords,
                    geometry=gpd.points_from_xy(
                        _df_pol_coords["longitud"].to_numpy(dtype=np.float64),
                        _df_pol_coords["latitud"].to_numpy(dtype=np.float64),
                    ),
                    crs="EPSG:4326",
                )
                joined_t = gpd.sjoin(
                    gdf_pts_t,
                    gdf_mr_t[["_fid_key", "geometry"]],
                    how="inner",
                    predicate="within",
                )
                if not joined_t.empty:
                    for fk, grp in joined_t.groupby("_fid_key"):
                        conteo_pts[str(fk)] = int(grp.index.nunique())

            meta_por_fid_t = {}
            inst_por_fid_t = {}
            sector_por_fid_t = {}

            for _, r_p in gdf_mr_t.iterrows():
                fk_p = str(r_p["_fid_key"])
                cant_p = int(conteo_pts.get(fk_p, 0))
                inst_por_fid_t[fk_p] = max(inst_por_fid_t.get(fk_p, 0), cant_p)

                val_med = r_p["Medidores"] if "Medidores" in r_p.index else 0
                try:
                    num_med = int(round(float(val_med))) if pd.notna(val_med) else 0
                except Exception:
                    num_med = 0
                meta_por_fid_t[fk_p] = max(meta_por_fid_t.get(fk_p, 0), num_med)

                sec_raw = r_p["Sector_comercial"] if "Sector_comercial" in r_p.index else None
                sector_por_fid_t[fk_p] = (
                    _limpiar_sector(sec_raw)
                    if pd.notna(sec_raw) and str(sec_raw).strip()
                    else "N/D"
                )

            sector_agg_t = {}
            for fk_p, sec_nom in sector_por_fid_t.items():
                if sec_nom not in sector_agg_t:
                    sector_agg_t[sec_nom] = {"sector": sec_nom, "db": 0, "inst": 0}
                sector_agg_t[sec_nom]["db"] += int(meta_por_fid_t.get(fk_p, 0))
                sector_agg_t[sec_nom]["inst"] += int(inst_por_fid_t.get(fk_p, 0))

            color_por_sector_t = {}
            pct_por_sector_t = {}
            for sec_k, vals_s in sector_agg_t.items():
                db_tot = int(vals_s["db"])
                inst_tot = int(vals_s["inst"])
                pct_s = round((inst_tot / db_tot) * 100.0, 1) if db_tot > 0 else 0.0
                dot_col = _color_semaforo_pol(pct_s, es_oscuro_p)
                color_por_sector_t[sec_k] = dot_col
                pct_por_sector_t[sec_k] = pct_s
                resumen_sec.append({
                    "sector": sec_k,
                    "db": db_tot,
                    "inst": inst_tot,
                    "pct": pct_s,
                    "color": dot_col,
                })

            resumen_sec.sort(key=lambda x: _clave_orden_sector(x["sector"]))

            inst_lista_t = []
            porc_lista_t = []
            color_pol_lista_t = []
            for _, r_p in gdf_mr_t.iterrows():
                fk_p = str(r_p["_fid_key"])
                sec_p = sector_por_fid_t.get(fk_p, "N/D")
                cant_p = int(conteo_pts.get(fk_p, 0))
                meta_p = int(meta_por_fid_t.get(fk_p, 0))
                pct_p = (
                    pct_por_sector_t.get(sec_p)
                    if sec_p in pct_por_sector_t
                    else (round((cant_p / meta_p) * 100.0, 1) if meta_p > 0 else 0.0)
                )
                col_p = color_por_sector_t.get(sec_p, _color_semaforo_pol(pct_p, es_oscuro_p))
                inst_lista_t.append(cant_p)
                porc_lista_t.append(pct_p)
                color_pol_lista_t.append(col_p)

            gdf_mr_t["instalados_api"] = inst_lista_t
            gdf_mr_t["porc_instalacion"] = porc_lista_t
            gdf_mr_t["color_avance"] = color_pol_lista_t
            geojson_out = gdf_mr_t.drop(columns=["_fid_key", "geom"], errors="ignore").to_json()
            return geojson_out, resumen_sec, m_lat_p, m_lon_p

        firma_pol_str = f"{len(df_pol_coords)}_{filtro_personal_prin}_{fecha_inicio}_{fecha_fin}"
        firma_mr_pol_str = f"{len(gdf_poligonos_mr) if gdf_poligonos_mr is not None else 0}"
        pol_geojson_str, resumen_sec_tab, m_lat_pol, m_lon_pol = _preparar_datos_mapa_poligonos(
            firma_pol_str,
            firma_mr_pol_str,
            ES_OSCURO,
            df_pol_coords,
            gdf_poligonos_mr,
        )

        api_key_pol = "cb1_26ji_1_864817f3cb73c0bdbe0daccd"
        tile_osm_pol = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        tile_dark_pol = f"https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}.png?key={api_key_pol}"
        tile_sat_pol = "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}"
        tile_light_pol = f"https://{{s}}.basemaps.cartocdn.com/rastertiles/light_all/{{z}}/{{x}}/{{y}}.png?key={api_key_pol}"

        mapa_pol_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body {{
                    margin: 0; padding: 0; width: 100%; height: 100%;
                    background: {THEME["card_bg"]};
                }}
                #map_pol_tab {{
                    width: 100%; height: 100%;
                    background: {THEME["card_bg"]};
                }}
                .leaflet-control-attribution {{ display: none !important; }}
                .btn-fullscreen-map {{
                    position: absolute;
                    top: 10px;
                    right: 10px;
                    z-index: 100000;
                    width: 32px;
                    height: 32px;
                    background: {THEME["card_bg"]};
                    color: {THEME["text"]};
                    border: 1px solid {THEME["border"]};
                    border-radius: 6px;
                    font-family: sans-serif;
                    font-size: 15px;
                    font-weight: 700;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.25);
                }}
                .leaflet-popup-content-wrapper, .leaflet-popup-tip {{
                    background-color: {THEME["popup_bg"]} !important;
                    color: {THEME["popup_text"]} !important;
                    border: 1px solid {THEME["popup_border"]} !important;
                }}
            </style>
        </head>
        <body>
            <div id="map_pol_tab"></div>
            <button id="btnFsMapPol" class="btn-fullscreen-map" title="Pantalla completa" onclick="toggleFullscreenMapPol()">⛶</button>
            <script>
                const canvasPol = L.canvas({{ padding: 0.5 }});
                const mapPol = L.map('map_pol_tab', {{ renderer: canvasPol }}).setView([{m_lat_pol}, {m_lon_pol}], 12);

                const baseOsmPol = L.tileLayer('{tile_osm_pol}', {{ maxZoom: 19 }});
                const baseDarkPol = L.tileLayer('{tile_dark_pol}', {{ subdomains: 'abcd', maxZoom: 20 }});
                const baseSatPol = L.tileLayer('{tile_sat_pol}', {{ maxZoom: 20 }});
                const baseLightPol = L.tileLayer('{tile_light_pol}', {{ subdomains: 'abcd', maxZoom: 20 }});

                ({ "false" if ES_OSCURO else "true" }) ? baseOsmPol.addTo(mapPol) : baseDarkPol.addTo(mapPol);

                let isFsPol = false;
                let savedIframeStylePol = null;

                function findOwnIframePol() {{
                    try {{
                        const iframes = window.parent.document.querySelectorAll('iframe');
                        for (const ifr of iframes) {{
                            if (ifr.contentWindow === window) return ifr;
                        }}
                    }} catch (e) {{}}
                    return null;
                }}

                function applyFallbackExpandPol(expand) {{
                    const ifr = findOwnIframePol();
                    if (!ifr) return;
                    if (expand) {{
                        if (!savedIframeStylePol) {{
                            savedIframeStylePol = {{
                                position: ifr.style.position,
                                top: ifr.style.top,
                                left: ifr.style.left,
                                width: ifr.style.width,
                                height: ifr.style.height,
                                zIndex: ifr.style.zIndex,
                                background: ifr.style.background
                            }};
                        }}
                        ifr.style.position = 'fixed';
                        ifr.style.top = '0px';
                        ifr.style.left = '0px';
                        ifr.style.width = '100vw';
                        ifr.style.height = '100vh';
                        ifr.style.zIndex = '999999';
                        ifr.style.background = '{THEME["card_bg"]}';
                    }} else if (savedIframeStylePol) {{
                        ifr.style.position = savedIframeStylePol.position;
                        ifr.style.top = savedIframeStylePol.top;
                        ifr.style.left = savedIframeStylePol.left;
                        ifr.style.width = savedIframeStylePol.width;
                        ifr.style.height = savedIframeStylePol.height;
                        ifr.style.zIndex = savedIframeStylePol.zIndex;
                        ifr.style.background = savedIframeStylePol.background;
                    }}
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 120);
                }}

                function toggleFullscreenMapPol() {{
                    const ifr = findOwnIframePol();
                    const targetEl = ifr || document.documentElement;
                    const fsDoc = (ifr && ifr.ownerDocument) ? ifr.ownerDocument : document;
                    const currentFs = fsDoc.fullscreenElement || fsDoc.webkitFullscreenElement || document.fullscreenElement || document.webkitFullscreenElement;

                    if (!currentFs && !isFsPol) {{
                        const req = targetEl.requestFullscreen || targetEl.webkitRequestFullscreen || document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
                        if (req) {{
                            Promise.resolve(req.call(targetEl)).catch(function() {{
                                isFsPol = true;
                                applyFallbackExpandPol(true);
                            }});
                        }} else {{
                            isFsPol = true;
                            applyFallbackExpandPol(true);
                        }}
                        document.getElementById('btnFsMapPol').innerHTML = '✕';
                    }} else {{
                        const exitReq = fsDoc.exitFullscreen || fsDoc.webkitExitFullscreen || document.exitFullscreen || document.webkitExitFullscreen;
                        if (currentFs && exitReq) {{
                            Promise.resolve(exitReq.call(fsDoc)).catch(function() {{}});
                        }}
                        isFsPol = false;
                        applyFallbackExpandPol(false);
                        document.getElementById('btnFsMapPol').innerHTML = '⛶';
                    }}
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 150);
                }}

                document.addEventListener('fullscreenchange', function() {{
                    const active = !!(document.fullscreenElement || isFsPol);
                    document.getElementById('btnFsMapPol').innerHTML = active ? '✕' : '⛶';
                    setTimeout(function() {{ mapPol.invalidateSize(); }}, 120);
                }});

                const polGeojsonTab = {pol_geojson_str};

                if (polGeojsonTab) {{
                    const polLayer = L.geoJSON(polGeojsonTab, {{
                        renderer: canvasPol,
                        style: function(feat) {{
                            const pr = feat.properties || {{}};
                            const pctVal = Number(pr.porc_instalacion ?? 0);
                            const fallbackCol = pctVal >= 70.0 ? '#16a34a' : (pctVal < 40.0 ? '#dc2626' : '#ca8a04');
                            const col = pr.color_avance || fallbackCol;
                            return {{
                                fillColor: col,
                                color: '#2563eb',
                                weight: 1.8,
                                fillOpacity: 0.45
                            }};
                        }},
                        onEachFeature: function(feat, layer) {{
                            const pr = feat.properties || {{}};
                            const instVal = Number(pr.instalados_api ?? 0).toLocaleString();
                            const metaVal = Number(pr.Medidores ?? 0).toLocaleString();
                            const popPol =
                                `<div style="font-size:12px;line-height:1.5;color:{THEME["popup_text"]};">` +
                                `<b>Polígono FID:</b> ${{pr.fid ?? pr.id ?? 'N/D'}}<br>` +
                                `<b>Sector Comercial:</b> ${{pr.Sector_comercial ?? 'N/D'}}<br>` +
                                `<b>Colonia:</b> ${{pr.Col_atl ?? pr.NOM_ASEN ?? 'N/D'}}<br>` +
                                `<b>Meta (BD):</b> ${{metaVal}}<br>` +
                                `<b>Instalados (API):</b> ${{instVal}}<br>` +
                                `<b>Avance:</b> ${{pr.porc_instalacion ?? 0}}%` +
                                `</div>`;
                            layer.bindPopup(popPol, {{ maxWidth: 280 }});
                        }}
                    }}).addTo(mapPol);

                    const validBounds = [];
                    polLayer.eachLayer(function(lyr) {{
                        if (lyr.getBounds && lyr.getBounds().isValid()) {{
                            const b = lyr.getBounds();
                            const c = b.getCenter();
                            if (c.lat >= 21.70 && c.lat <= 22.05 && c.lng >= -102.45 && c.lng <= -102.10) {{
                                validBounds.push(b);
                            }}
                        }}
                    }});

                    if (validBounds.length > 0) {{
                        let merged = validBounds[0];
                        for (let i = 1; i < validBounds.length; i++) {{
                            merged.extend(validBounds[i]);
                        }}
                        mapPol.fitBounds(merged, {{ padding: [20, 20], maxZoom: 13 }});
                    }} else {{
                        mapPol.setView([{m_lat_pol}, {m_lon_pol}], 12);
                    }}
                }}

                L.control.layers(
                    {{
                        "OpenStreetMap": baseOsmPol,
                        "Modo Oscuro (CARTO)": baseDarkPol,
                        "Satélite con Calles": baseSatPol,
                        "Vista Clara": baseLightPol
                    }},
                    {{}},
                    {{ position: 'topleft' }}
                ).addTo(mapPol);
            </script>
        </body>
        </html>
        """

        col_res_pol_tab, col_map_pol_tab = st.columns([1.05, 1.85])

        with col_res_pol_tab:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title' style='font-size:18px;font-weight:800;margin-bottom:8px;'>Resumen por Sector</p>",
                    unsafe_allow_html=True,
                )
                if resumen_sec_tab:
                    filas_pol_html = []
                    for item_s in resumen_sec_tab:
                        pct_val = float(item_s["pct"])
                        pct_bar = min(max(pct_val, 0.0), 100.0)
                        col_b = item_s["color"]
                        filas_pol_html.append(
                            f'<div style="display:grid; grid-template-columns: 0.9fr 1fr 1fr 1.15fr; align-items:center; gap:6px; padding:10px 6px; border-bottom:1px solid {THEME["border"]}; font-size:13.5px;">'
                            f'<div style="display:flex; align-items:center; gap:8px; font-weight:700; font-size:14px; color:{THEME["text"]};">'
                            f'<span style="width:10px; height:10px; border-radius:50%; background:{col_b}; display:inline-block; flex-shrink:0;"></span>'
                            f'<span>{item_s["sector"]}</span>'
                            f'</div>'
                            f'<div style="text-align:center; font-size:13.5px; color:{THEME["text"]}; opacity:0.9;">{item_s["db"]:,}</div>'
                            f'<div style="text-align:center; font-size:14px; font-weight:700; color:{THEME["text"]};">{item_s["inst"]:,}</div>'
                            f'<div style="text-align:right;">'
                            f'<div style="font-weight:700; color:{THEME["text"]}; font-size:13px; margin-bottom:3px;">{pct_val:.1f}%</div>'
                            f'<div style="width:100%; height:7px; border-radius:999px; background:rgba(148,163,184,0.25); overflow:hidden;">'
                            f'<div style="width:{pct_bar}%; height:100%; border-radius:999px; background:{col_b};"></div>'
                            f'</div>'
                            f'</div>'
                            f'</div>'
                        )
                    tabla_sec_pol_html = (
                        f'<div style="display:grid; grid-template-columns: 0.9fr 1fr 1fr 1.15fr; gap:6px; padding:8px 6px 10px 6px; border-bottom:1px solid {THEME["border"]}; font-size:13px; font-weight:700; color:{THEME["text"]}; opacity:0.9;">'
                        f'<div>Sector</div>'
                        f'<div style="text-align:center;">Medidores (BD)</div>'
                        f'<div style="text-align:center;">Instalados (API)</div>'
                        f'<div style="text-align:right;">Avance</div>'
                        f'</div>'
                        f'<div style="max-height:610px; overflow-y:auto; padding-right:2px;">'
                        f'{"".join(filas_pol_html)}'
                        f'</div>'
                    )
                    st.markdown(tabla_sec_pol_html, unsafe_allow_html=True)
                else:
                    st.info("No hay información de sectores disponible.")

        with col_map_pol_tab:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Mapa de Instalaciones (Externo vs MIAA)</p>",
                    unsafe_allow_html=True,
                )
                _components_html_pol(mapa_pol_html, height=650, scrolling=False)
    else:
        st.info("No hay polígonos disponibles para mostrar en el mapa.")

        
# ------------------------------------------------------------------------------
# SECCIÓN 9.2 PESTAÑA: SEGUIMIENTO DIARIO DE RUTAS E INSTALADORES
# ------------------------------------------------------------------------------
with tab_rutas_diarias:
    st.markdown(
        "<p class='section-title-xl' style='margin-bottom:5px;'>🛣️ Seguimiento Diario de Rutas e Instalaciones por Personal</p>",
        unsafe_allow_html=True,
    )

    if not df.empty and "fecha_dt" in df.columns and not df["fecha_dt"].isna().all():
        df_rutas_base = df.dropna(subset=["fecha_dt"])
        fechas_dt_rutas = df_rutas_base["fecha_dt"].dt.date
        max_fecha_ruta = fechas_dt_rutas.max()
    else:
        df_rutas_base = df.iloc[0:0]
        fechas_dt_rutas = None
        max_fecha_ruta = datetime.date.today()

    with st.container(border=True):
        st.markdown(
            "<p style='font-size:13px; font-weight:bold; margin-bottom:8px;'>🔍 Filtros de Fecha y Tipo de Personal</p>",
            unsafe_allow_html=True,
        )
        col_r1, col_r2 = st.columns([1.2, 1])

        with col_r1:
            fecha_sel_rutas = st.date_input(
                "Seleccionar Fecha para Ruta",
                value=max_fecha_ruta,
                key="filtro_fecha_diaria_rutas",
            )

        with col_r2:
            tipo_personal_sel = st.selectbox(
                "Tipo de Personal",
                options=["Todos", "Interno MIAA", "Externo"],
                index=0,
                key="filtro_tipo_personal_rutas",
            )

        if not df_rutas_base.empty and fechas_dt_rutas is not None:
            df_rutas_dia = df_rutas_base[fechas_dt_rutas == fecha_sel_rutas]
            if tipo_personal_sel == "Interno MIAA":
                df_rutas_dia = df_rutas_dia[~df_rutas_dia["usuarioExterno"]]
            elif tipo_personal_sel == "Externo":
                df_rutas_dia = df_rutas_dia[df_rutas_dia["usuarioExterno"]]
        else:
            df_rutas_dia = df_rutas_base.iloc[0:0]

    usuarios_disponibles = (
        sorted(df_rutas_dia["usuarioNombre"].unique().tolist())
        if not df_rutas_dia.empty
        else []
    )

    with st.expander("👷‍♂️ Filtrar y Seleccionar Instaladores en el Mapa", expanded=False):
        if usuarios_disponibles:
            cols_check = st.columns(4)
            usuarios_seleccionados_manual = []

            for i, usr in enumerate(usuarios_disponibles):
                session_key = f"chk_map_usr_{usr}"
                if session_key not in st.session_state:
                    st.session_state[session_key] = False

                with cols_check[i % 4]:
                    if st.checkbox(f"{usr}", key=session_key):
                        usuarios_seleccionados_manual.append(usr)
        else:
            usuarios_seleccionados_manual = []
            st.info("No hay instaladores disponibles para la fecha seleccionada.")

    if usuarios_seleccionados_manual and not df_rutas_dia.empty:
        df_rutas_filtrada = df_rutas_dia[
            df_rutas_dia["usuarioNombre"].isin(usuarios_seleccionados_manual)
        ]
        usuarios_activos_mapa = usuarios_seleccionados_manual
    else:
        df_rutas_filtrada = df_rutas_dia
        usuarios_activos_mapa = usuarios_disponibles

    tot_inst_ruta = len(df_rutas_filtrada)
    tot_instaladores_act = len(usuarios_activos_mapa)
    prom_inst_persona = (
        round(tot_inst_ruta / tot_instaladores_act, 1) if tot_instaladores_act > 0 else 0.0
    )

    if not df_rutas_filtrada.empty:
        hora_primera = df_rutas_filtrada["fecha_dt"].min().strftime("%H:%M")
        hora_ultima = df_rutas_filtrada["fecha_dt"].max().strftime("%H:%M")
        rango_horario_str = f"{hora_primera} - {hora_ultima}"
    else:
        rango_horario_str = "N/A"

    rk1, rk2, rk3, rk4 = st.columns(4)
    with rk1:
        st.markdown(
            render_metric_card("Instalaciones del Día", f"{tot_inst_ruta:,}", "fa-solid fa-route", "#0284c7"),
            unsafe_allow_html=True,
        )
    with rk2:
        st.markdown(
            render_metric_card("Instaladores Activos", f"{tot_instaladores_act:,}", "fa-solid fa-user-check", "#16a34a"),
            unsafe_allow_html=True,
        )
    with rk3:
        st.markdown(
            render_metric_card("Prom. por Instalador", f"{prom_inst_persona}", "fa-solid fa-calculator", "#d97706"),
            unsafe_allow_html=True,
        )
    with rk4:
        st.markdown(
            render_metric_card("Jornada Detectada", f"{rango_horario_str}", "fa-solid fa-clock", "#9333ea"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

    col_m_ruta, col_t_ruta = st.columns([1.7, 1.3])

    with col_m_ruta:
        with st.container(border=True):
            st.markdown(
                f"<p style='font-size:13px; font-weight:bold; margin-bottom:4px;'>🗺️ Mapa de Rutas Diarias por Personal ({fecha_sel_rutas.strftime('%d/%m/%Y') if fecha_sel_rutas else ''})</p>",
                unsafe_allow_html=True,
            )

            df_mapa_ruta = (
                df_rutas_filtrada.dropna(subset=["latitud", "longitud"]).sort_values("fecha_dt")
                if not df_rutas_filtrada.empty
                and "latitud" in df_rutas_filtrada.columns
                and "longitud" in df_rutas_filtrada.columns
                else df_rutas_filtrada.iloc[0:0]
            )

            if not df_mapa_ruta.empty:
                r_lat_c = float(df_mapa_ruta["latitud"].mean())
                r_lon_c = float(df_mapa_ruta["longitud"].mean())
            else:
                r_lat_c, r_lon_c = lat_centro, lon_centro

            mapa_rutas = folium.Map(
                location=[r_lat_c, r_lon_c],
                zoom_start=13,
                tiles=None,
                prefer_canvas=True,
            )
            agregar_capas_base(mapa_rutas)

            if gdf_colonias is not None and not gdf_colonias.empty:
                folium.GeoJson(
                    gdf_colonias,
                    name="Polígonos de Colonias",
                    style_function=lambda x: {
                        "fillColor": AZUL_TEXTO,
                        "color": AZUL_TEXTO,
                        "weight": 1.2,
                        "fillOpacity": 0.08,
                    },
                    highlight_function=lambda x: {
                        "fillColor": THEME["pol_hi_fill"],
                        "color": THEME["pol_hi_line"],
                        "weight": 2.5,
                        "fillOpacity": 0.28,
                    },
                    tooltip=folium.GeoJsonTooltip(
                        fields=["Col_atl", "Sector", "Distrito"],
                        aliases=["Colonia:", "Sector:", "Distrito:"],
                        style=(
                            f"background-color: {THEME['popup_bg']}; color: {THEME['popup_text']}; "
                            f"border: 1px solid {THEME['popup_border']}; "
                            "font-size: 11px; padding: 6px; border-radius: 4px;"
                        ),
                    ),
                ).add_to(mapa_rutas)

            paleta_colores_ext = [
                AZUL_TEXTO, "#22c55e", "#f59e0b", "#d400ff", "#f43f5e",
                "#06b6d4", "#84cc16", "#ec4899", "#6366f1", "#14b8a6",
                "#fb923c", "#a855f7", "#10b981", "#eab308", "#e879f9",
                "#94a3b8", "#f97316", "#38bdf8", "#4ade80", "#facc15",
            ]
            usuarios_unicos_mapa = (
                df_mapa_ruta["usuarioNombre"].unique().tolist()
                if not df_mapa_ruta.empty
                else []
            )
            mapa_color_usuario = {
                usr: paleta_colores_ext[i % len(paleta_colores_ext)]
                for i, usr in enumerate(usuarios_unicos_mapa)
            }

            col_cli_p = next(
                (c for c in ["cliente", "numeroCliente", "nombreCliente"] if c in df_mapa_ruta.columns),
                None,
            )
            col_ser_p = next(
                (c for c in ["serieMedidor", "serie"] if c in df_mapa_ruta.columns),
                None,
            )

            for usr in usuarios_unicos_mapa:
                df_usr = df_mapa_ruta[df_mapa_ruta["usuarioNombre"] == usr].sort_values("fecha_dt")
                c_usr = mapa_color_usuario[usr]
                puntos_linea = [
                    [float(a), float(b)]
                    for a, b in zip(df_usr["latitud"].to_numpy(), df_usr["longitud"].to_numpy())
                ]

                if len(puntos_linea) > 1:
                    folium.PolyLine(
                        puntos_linea, color=c_usr, weight=2.5, opacity=0.45, tooltip=f"Ruta de {usr}"
                    ).add_to(mapa_rutas)
                    AntPath(
                        locations=puntos_linea,
                        color=c_usr,
                        pulse_color="#ffffff",
                        weight=4,
                        opacity=0.9,
                        dash_array=[15, 25],
                        delay=800,
                        symbol="▶",
                        tooltip=f"Recorrido: {usr}",
                    ).add_to(mapa_rutas)

                total_usr_pts = len(df_usr)
                for orden_i, (_, row_r) in enumerate(df_usr.iterrows(), start=1):
                    lat_i, lon_i = float(row_r["latitud"]), float(row_r["longitud"])
                    nombre_usr = str(row_r.get("usuarioNombre", "N/A"))
                    predio_r = str(row_r.get("predio_viv", "N/A"))
                    cliente_r = str(row_r[col_cli_p]) if col_cli_p and pd.notna(row_r[col_cli_p]) else "N/A"
                    serie_r = str(row_r[col_ser_p]) if col_ser_p and pd.notna(row_r[col_ser_p]) else "N/A"
                    domicilio_r = str(row_r.get("domicilio", "N/A"))
                    colonia_r = str(row_r.get("colonia", "N/A"))
                    lugar_r = str(row_r.get("tipo_instalacion_nombre", row_r.get("lugarInstalacion", "N/A")))

                    anom_raw = row_r.get("anomalia_nombre", "SIN ANOMALÍA / REGULAR")
                    anomalia_r = str(anom_raw).strip() if pd.notna(anom_raw) else "SIN ANOMALÍA / REGULAR"
                    hora_r = row_r["fecha_dt"].strftime("%H:%M:%S") if pd.notna(row_r["fecha_dt"]) else "N/A"

                    anom_upper = anomalia_r.upper()
                    es_normal = (
                        anom_upper in ("", "NAN", "NONE")
                        or "SIN" in anom_upper
                        or "REGULAR" in anom_upper
                        or "BUENO" in anom_upper
                    )
                    tiene_anomalia = not es_normal

                    color_anom_txt = THEME["anom_warn"] if tiene_anomalia else THEME["anom_ok"]
                    popup_html = f"""
                    <div style="font-size: 11px; line-height: 1.4; color: {THEME['popup_text']}; min-width: 180px;">
                        <b>📍 Detalle de Instalación (#{orden_i})</b><br>
                        <b>Instalador:</b> {nombre_usr}<br>
                        <b>Hora:</b> {hora_r}<br>
                        <b>Predio:</b> {predio_r}<br>
                        <b>Cliente:</b> {cliente_r}<br>
                        <b>Serie:</b> {serie_r}<br>
                        <b>Domicilio:</b> {domicilio_r}<br>
                        <b>Colonia:</b> {colonia_r}<br>
                        <b>Lugar:</b> {lugar_r}<br>
                        <b>Anomalía:</b> <span style="color: {color_anom_txt}; font-weight: bold;">{anomalia_r}</span>
                    </div>
                    """
                    popup_obj = folium.Popup(popup_html, max_width=280)

                    if orden_i == 1:
                        icon_inicio = folium.DivIcon(
                            html=f'''<div style="display: flex; align-items: center; gap: 4px;"><div style="background-color: #16a34a; width: 22px; height: 22px; border-radius: 50%; border: 2px solid white; display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 5px rgba(0,0,0,0.3);"><i class="fa-solid fa-play" style="color: white; font-size: 9px;"></i></div><span style="background: {THEME['legend_box_bg']}; color: #22c55e; padding: 1px 5px; border-radius: 4px; font-size: 11px; font-weight: bold; border: 1px solid {THEME['border']};">{orden_i}</span></div>''',
                            icon_size=(50, 24),
                            icon_anchor=(11, 12),
                        )
                        folium.Marker([lat_i, lon_i], popup=popup_obj, tooltip=f"Inicio Ruta #{orden_i}: {usr}", icon=icon_inicio).add_to(mapa_rutas)
                    elif orden_i == total_usr_pts:
                        icon_fin = folium.DivIcon(
                            html=f'''<div style="display: flex; align-items: center; gap: 4px;"><div style="background-color: #e11d48; width: 22px; height: 22px; border-radius: 50%; border: 2px solid white; display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 5px rgba(0,0,0,0.3);"><i class="fa-solid fa-flag-checkered" style="color: white; font-size: 9px;"></i></div><span style="background: {THEME['legend_box_bg']}; color: #f43f5e; padding: 1px 5px; border-radius: 4px; font-size: 11px; font-weight: bold; border: 1px solid {THEME['border']};">{orden_i}</span></div>''',
                            icon_size=(50, 24),
                            icon_anchor=(11, 12),
                        )
                        folium.Marker([lat_i, lon_i], popup=popup_obj, tooltip=f"Fin Ruta #{orden_i}: {usr}", icon=icon_fin).add_to(mapa_rutas)
                    else:
                        if tiene_anomalia:
                            icon_anomalia = folium.DivIcon(
                                html=f'''<div style="display: flex; align-items: center; gap: 4px;"><div style="background-color: #eab308; width: 20px; height: 20px; border-radius: 50%; border: 2px solid #ffffff; display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"><i class="fa-solid fa-triangle-exclamation" style="color: #0f172a; font-size: 8px;"></i></div><span style="background: {THEME['legend_box_bg']}; color: #f59e0b; padding: 1px 5px; border-radius: 4px; font-size: 11px; font-weight: bold; border: 1px solid {THEME['border']};">{orden_i}</span></div>''',
                                icon_size=(50, 22),
                                icon_anchor=(10, 11),
                            )
                            folium.Marker([lat_i, lon_i], popup=popup_obj, tooltip=f"⚠️ Anomalía #{orden_i} ({usr}): {anomalia_r}", icon=icon_anomalia).add_to(mapa_rutas)
                        else:
                            icon_num = folium.DivIcon(
                                html=f'''<div style="display: flex; align-items: center; gap: 4px;"><div style="background-color: {c_usr}; width: 12px; height: 12px; border-radius: 50%; border: 1.5px solid white; box-shadow: 0 1px 3px rgba(0,0,0,0.35);"></div><span style="background: {THEME['legend_box_bg']}; color: {THEME['text']}; padding: 1px 5px; border-radius: 4px; font-size: 11px; font-weight: bold; border: 1px solid {THEME['border']};">{orden_i}</span></div>''',
                                icon_size=(45, 20),
                                icon_anchor=(6, 10),
                            )
                            folium.Marker([lat_i, lon_i], popup=popup_obj, tooltip=f"Punto #{orden_i}: {usr}", icon=icon_num).add_to(mapa_rutas)

            folium.LayerControl(position="topleft").add_to(mapa_rutas)

            key_mapa_rutas = f"mapa_rutas_diarias_{fecha_sel_rutas}_{tipo_personal_sel}_{len(df_mapa_ruta)}"
            render_st_folium_seguro(mapa_rutas, width=750, height=450, key=key_mapa_rutas)
            del mapa_rutas

            st.markdown(
                f"""
                <div style="display: flex; justify-content: center; align-items: center; gap: 15px; margin-top: 4px; padding-top: 4px; border-top: 1px solid {THEME['border']}; font-size: 11px; color: {THEME['legend_text_sec']}; flex-wrap: wrap;">
                    <div style="display: flex; align-items: center; gap: 4px;">
                        <div style="background-color: #16a34a; width: 12px; height: 12px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            <i class="fa-solid fa-play" style="color: white; font-size: 5px;"></i>
                        </div>
                        <span><b>Inicio (#1)</b></span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 4px;">
                        <div style="background-color: #e11d48; width: 12px; height: 12px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            <i class="fa-solid fa-flag-checkered" style="color: white; font-size: 5px;"></i>
                        </div>
                        <span><b>Meta / Fin</b></span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 4px;">
                        <div style="background-color: {AZUL_TEXTO}; width: 8px; height: 8px; border-radius: 50%; border: 1px solid {THEME['text']};"></div>
                        <span><b>Secuencia numérica</b></span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 4px;">
                        <div style="background-color: #eab308; width: 12px; height: 12px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            <i class="fa-solid fa-triangle-exclamation" style="color: #0f172a; font-size: 5px;"></i>
                        </div>
                        <span><b>Anomalía</b></span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_t_ruta:
        with st.container(border=True):
            st.markdown(
                "<p style='font-size:13px; font-weight:bold; margin-bottom:4px;'>📊 Resumen de Instalaciones por Usuario</p>",
                unsafe_allow_html=True,
            )

            if not df_rutas_filtrada.empty:
                def evaluar_eficiencia_usuario(df_sub):
                    coords_sub = df_sub[["latitud", "longitud", "fecha_dt"]].dropna().sort_values("fecha_dt")
                    if coords_sub.empty:
                        return "Sin registro de puntos"
                    if len(coords_sub) <= 2:
                        return "Alta (Óptima)"

                    lats = coords_sub["latitud"].to_numpy(dtype=np.float64)
                    lons = coords_sub["longitud"].to_numpy(dtype=np.float64)

                    R = 6371000.0
                    phi = np.radians(lats)
                    lam = np.radians(lons)
                    dphi = phi[1:] - phi[:-1]
                    dlam = lam[1:] - lam[:-1]
                    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi[:-1]) * np.cos(phi[1:]) * np.sin(dlam / 2.0) ** 2
                    distancias_m = R * 2.0 * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))

                    distancia_total = float(np.sum(distancias_m))
                    distancia_promedio = float(np.mean(distancias_m))

                    if distancia_promedio > 150 or (np.std(distancias_m) > 120 and distancia_total > 500):
                        return "Baja (Cruzada / Ineficiente)"
                    elif distancia_promedio > 80:
                        return "Media (Sinuosa)"
                    else:
                        return "Alta (Secuencial)"

                dict_eficiencias = {
                    usr_k: evaluar_eficiencia_usuario(df_u)
                    for usr_k, df_u in df_rutas_filtrada.groupby("usuarioNombre")
                }

                df_resumen_usr = df_rutas_filtrada.groupby(
                    ["usuarioNombre", "usuarioExterno"], as_index=False
                ).agg(
                    Total_Instalaciones=("fecha_dt", "count"),
                    Primera_Instalacion=("fecha_dt", lambda x: x.min().strftime("%H:%M")),
                    Ultima_Instalacion=("fecha_dt", lambda x: x.max().strftime("%H:%M")),
                )

                df_resumen_usr["Tipo Personal"] = np.where(
                    df_resumen_usr["usuarioExterno"], "Externo", "Interno MIAA"
                )
                df_resumen_usr["Eficiencia"] = (
                    df_resumen_usr["usuarioNombre"].map(dict_eficiencias).fillna("Sin registro de puntos")
                )
                df_resumen_usr = df_resumen_usr.sort_values(by="Total_Instalaciones", ascending=False)

                df_tabla_mostrar = df_resumen_usr[
                    ["usuarioNombre", "Total_Instalaciones", "Primera_Instalacion", "Ultima_Instalacion", "Eficiencia"]
                ].rename(
                    columns={
                        "usuarioNombre": "Instalador",
                        "Total_Instalaciones": "Total",
                        "Primera_Instalacion": "Inicio",
                        "Ultima_Instalacion": "Fin",
                    }
                )

                st.dataframe(df_tabla_mostrar, use_container_width=True, hide_index=True, height=220)

                df_grafica_usr = df_resumen_usr.rename(
                    columns={"usuarioNombre": "Instalador", "Total_Instalaciones": "Total"}
                )

                fig_usr_bar = px.bar(
                    df_grafica_usr,
                    x="Total",
                    y="Instalador",
                    orientation="h",
                    text="Total",
                    color="Tipo Personal",
                    color_discrete_map={
                        "Externo": "#f59e0b" if ES_OSCURO else "#d97706",
                        "Interno MIAA": "#22c55e" if ES_OSCURO else "#16a34a",
                    },
                )
                fig_usr_bar.update_traces(
                    textposition="outside",
                    textfont_size=9,
                    textfont_color=THEME["plotly_font"],
                )
                aplicar_estilo_plotly(
                    fig_usr_bar,
                    margin=dict(t=25, b=10, l=5, r=15),
                    height=245,
                    xaxis=dict(showgrid=True, gridcolor=THEME["plotly_grid"], title=None),
                    yaxis=dict(showgrid=False, title=None, categoryorder="total ascending"),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.05,
                        xanchor="left",
                        x=0,
                        font=dict(color=THEME["plotly_font"]),
                        title=dict(text=""),
                    ),
                )
                st.plotly_chart(
                    fig_usr_bar,
                    use_container_width=True,
                    key=f"grafico_barras_instaladores_ruta_{THEME['modo']}",
                )
                del df_resumen_usr, df_tabla_mostrar, df_grafica_usr
            else:
                st.info("No hay instaladores activos en el mapa.")

    # ========================================================================================
    # SECCIÓN 9.3 TABLA: DETALLE CRONOLÓGICO DE INSTALACIONES DE LA RUTA (CON NÚMERO DE PUNTO) 
    # ========================================================================================
    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            "<p class='section-title-lg'>📑 Detalle Cronológico de Instalaciones de la Ruta</p>",
            unsafe_allow_html=True,
        )

        if not df_rutas_filtrada.empty:
            df_cron_ord = df_rutas_filtrada.sort_values(
                by=["usuarioNombre", "fecha_dt"], ascending=[True, True]
            )
            pts_seq = df_cron_ord.groupby("usuarioNombre").cumcount() + 1

            col_cli_c = next(
                (c for c in ["cliente", "numeroCliente", "nombreCliente"] if c in df_cron_ord.columns),
                None,
            )
            col_ser_c = next(
                (c for c in ["serieMedidor", "serie"] if c in df_cron_ord.columns),
                None,
            )

            df_tabla_final_cron = pd.DataFrame(
                {
                    "#": pts_seq,
                    "Hora": df_cron_ord["fecha_dt"].dt.strftime("%H:%M:%S"),
                    "Instalador": df_cron_ord["usuarioNombre"],
                    "Personal": np.where(df_cron_ord["usuarioExterno"], "Externo", "Interno MIAA"),
                    "Cliente": df_cron_ord[col_cli_c].astype(str) if col_cli_c else "N/A",
                    "Predio": df_cron_ord["predio_viv"] if "predio_viv" in df_cron_ord.columns else "N/A",
                    "Domicilio": df_cron_ord["domicilio"].astype(str) if "domicilio" in df_cron_ord.columns else "N/A",
                    "Colonia": df_cron_ord["colonia"].astype(str) if "colonia" in df_cron_ord.columns else "N/A",
                    "Serie": df_cron_ord[col_ser_c].astype(str) if col_ser_c else "N/A",
                    "Lugar": df_cron_ord["tipo_instalacion_nombre"].astype(str) if "tipo_instalacion_nombre" in df_cron_ord.columns else "N/A",
                    "Anomalía": df_cron_ord["anomalia_nombre"].astype(str) if "anomalia_nombre" in df_cron_ord.columns else "N/A",
                    "Latitud": pd.to_numeric(df_cron_ord["latitud"], errors="coerce"),
                    "Longitud": pd.to_numeric(df_cron_ord["longitud"], errors="coerce"),
                },
                index=df_cron_ord.index,
            ).sort_values(by=["Instalador", "#"], ascending=[True, False])

            st.dataframe(
                df_tabla_final_cron,
                use_container_width=True,
                hide_index=True,
                height=300,
                column_config={
                    "#": st.column_config.NumberColumn("#", format="%d", width="small")
                },
            )
            del df_cron_ord, df_tabla_final_cron
        else:
            st.info("No hay registros cronológicos para mostrar con los filtros actuales.")

# ------------------------------------------------------------------------------
# SECCIÓN 10 PESTAÑA: ANÁLISIS DE ANOMALÍAS
# ------------------------------------------------------------------------------
with tab_anomalias:
    st.markdown(
        "<p class='section-title-xl'>⚠️ Análisis Completo de Anomalías en Instalaciones</p>",
        unsafe_allow_html=True,
    )

    if not df_filtrado.empty and "anomalia_nombre" in df_filtrado.columns:
        df_con_anomalia = df_filtrado[df_filtrado["anomalia_nombre"] != "SIN ANOMALÍA / REGULAR"]
    else:
        df_con_anomalia = df_filtrado.iloc[0:0]

    total_anomalias_reg = len(df_con_anomalia)
    total_reg_anom_tab = len(df_filtrado)
    pct_anomalias = (
        round((total_anomalias_reg / total_reg_anom_tab) * 100, 2)
        if total_reg_anom_tab > 0
        else 0.0
    )
    tipos_unicos_anomalias = (
        int(df_con_anomalia["anomalia_nombre"].nunique())
        if not df_con_anomalia.empty
        else 0
    )

    a_k1, a_k2, a_k3, a_k4 = st.columns(4)
    with a_k1:
        st.markdown(
            render_metric_card("Total con Anomalía", f"{total_anomalias_reg:,}", "fa-solid fa-triangle-exclamation", "#e11d48"),
            unsafe_allow_html=True,
        )
    with a_k2:
        st.markdown(
            render_metric_card("Tipos de Anomalías", f"{tipos_unicos_anomalias:,}", "fa-solid fa-list-check", "#d97706"),
            unsafe_allow_html=True,
        )
    with a_k3:
        st.markdown(
            render_metric_card("% Incidencia", f"{pct_anomalias}%", "fa-solid fa-percent", "#9333ea"),
            unsafe_allow_html=True,
        )
    with a_k4:
        st.markdown(
            render_metric_card("Instalaciones Regulares", f"{(total_reg_anom_tab - total_anomalias_reg):,}", "fa-solid fa-clipboard-check", "#0284c7"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

    col_anom_g1, col_anom_g2 = st.columns([1.5, 1])

    with col_anom_g1:
        with st.container(border=True):
            st.markdown(
                "<p class='section-title'>Distribución por Tipo de Anomalía</p>",
                unsafe_allow_html=True,
            )
            if not df_con_anomalia.empty:
                df_counts_anom = (
                    df_con_anomalia["anomalia_nombre"]
                    .value_counts()
                    .rename_axis("Anomalía")
                    .reset_index(name="Cantidad")
                )
                fig_anom_bar = px.bar(
                    df_counts_anom,
                    x="Cantidad",
                    y="Anomalía",
                    orientation="h",
                    text="Cantidad",
                    color="Anomalía",
                    color_discrete_sequence=px.colors.qualitative.Bold,
                )
                fig_anom_bar.update_traces(
                    textposition="outside",
                    textfont_size=10,
                    textfont_color=THEME["plotly_font"],
                )
                aplicar_estilo_plotly(
                    fig_anom_bar,
                    margin=dict(t=10, b=10, l=10, r=30),
                    height=270,
                    xaxis=dict(showgrid=True, gridcolor=THEME["plotly_grid"], title=None),
                    yaxis=dict(showgrid=False, title=None, categoryorder="total ascending"),
                    showlegend=False,
                )
                st.plotly_chart(
                    fig_anom_bar,
                    use_container_width=True,
                    key=f"anomalias_dist_bar_{THEME['modo']}",
                )
                del df_counts_anom
            else:
                st.info("No se registran anomalías en el periodo o filtros seleccionados.")

    with col_anom_g2:
        with st.container(border=True):
            st.markdown(
                "<p class='section-title'>Proporción: Con Anomalía vs Regular</p>",
                unsafe_allow_html=True,
            )
            if total_reg_anom_tab > 0:
                df_prop = pd.DataFrame({
                    "Estado": ["Con Anomalía", "Regular / Sin Anomalía"],
                    "Cantidad": [total_anomalias_reg, total_reg_anom_tab - total_anomalias_reg],
                })
                fig_prop_pie = px.pie(
                    df_prop,
                    names="Estado",
                    values="Cantidad",
                    hole=0.5,
                    color="Estado",
                    color_discrete_map={
                        "Con Anomalía": "#f43f5e" if ES_OSCURO else "#e11d48",
                        "Regular / Sin Anomalía": AZUL_TEXTO,
                    },
                )
                fig_prop_pie.update_traces(
                    textinfo="value+percent", textfont=dict(size=11, color=THEME["plotly_font"])
                )
                aplicar_estilo_plotly(
                    fig_prop_pie,
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=270,
                    showlegend=True,
                    legend=dict(orientation="h", y=-0.2, font=dict(size=9, color=THEME["plotly_font"])),
                )
                st.plotly_chart(
                    fig_prop_pie,
                    use_container_width=True,
                    key=f"anomalias_prop_pie_{THEME['modo']}",
                )
                del df_prop
            else:
                st.info("Sin datos para mostrar proporción.")

    st.markdown(
        "<p class='section-title-lg' style='margin-top:20px; margin-bottom:8px;'>📋 Detalle de Registros con Anomalías Detectadas</p>",
        unsafe_allow_html=True,
    )
    if not df_con_anomalia.empty:
        terminos_excluidos = [
            "foto", "fecharegistro", "fechamodificacion", "uuid",
            "horafin", "lecturaanterior", "lecturaactual", "folio",
            "fecha_dt", "semana", "fecha_dia", "anio_mes", "periodo_mes",
        ]
        cols_keep = [
            c for c in df_con_anomalia.columns
            if not any(term in c.lower() for term in terminos_excluidos)
        ]
        df_tabla_anom = df_con_anomalia[cols_keep].copy()
        if "fechaInstalacion" in df_tabla_anom.columns:
            df_tabla_anom["fechaInstalacion"] = pd.to_datetime(
                df_tabla_anom["fechaInstalacion"], errors="coerce"
            ).dt.strftime("%d/%m/%Y %H:%M:%S")
        st.dataframe(df_tabla_anom, use_container_width=True)
        del df_tabla_anom
    else:
        st.success(
            "¡Excelente! No hay registros con anomalías reportadas para los filtros seleccionados."
        )

# ------------------------------------------------------------------------------
# SECCIÓN 13 Y 14 PESTAÑA: TABLA BASE DE DATOS COMPLETA (PG VECTORIZADO)
# ------------------------------------------------------------------------------
with tab_tabla:
    df_usuarios_miaa_medidor = cargar_usuarios_miaa_conmedidor_db()

    st.markdown(
        "<p class='section-title-xl'>📋 Registros de la Tabla: usuarios_miaa_conmedidor</p>",
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown(
            "<p style='font-size:13px; font-weight:bold; margin-bottom:8px;'>🔍 Filtros de Búsqueda Global en toda la Base de Datos</p>",
            unsafe_allow_html=True,
        )
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            filtro_serie = st.text_input(
                "Filtrar por Número de Serie",
                placeholder="Ej. _Serie...",
                key="filtro_tab_serie_miaa",
            )
        with col_f2:
            filtro_medidor = st.text_input(
                "Filtrar por Número de Medidor",
                placeholder="Ej. Medidor...",
                key="filtro_tab_medidor_miaa",
            )
        with col_f3:
            filtro_predio = st.text_input(
                "Filtrar por Predio",
                placeholder="Ej. Predio_Viv...",
                key="filtro_tab_predio_miaa",
            )

    df_tabla_filtrada = df_usuarios_miaa_medidor

    if not df_tabla_filtrada.empty:
        if filtro_serie:
            col_s = next((c for c in ["_Serie", "serie", "serieMedidor"] if c in df_tabla_filtrada.columns), None)
            if col_s:
                df_tabla_filtrada = df_tabla_filtrada[
                    df_tabla_filtrada[col_s].astype(str).str.contains(filtro_serie, case=False, na=False, regex=False)
                ]

        if filtro_medidor:
            col_m = next((c for c in ["Medidor", "medidorId", "medidor"] if c in df_tabla_filtrada.columns), None)
            if col_m:
                df_tabla_filtrada = df_tabla_filtrada[
                    df_tabla_filtrada[col_m].astype(str).str.contains(filtro_medidor, case=False, na=False, regex=False)
                ]

        if filtro_predio:
            col_p = next((c for c in ["Predio_Viv", "predio", "numeroPredio"] if c in df_tabla_filtrada.columns), None)
            if col_p:
                df_tabla_filtrada = df_tabla_filtrada[
                    df_tabla_filtrada[col_p].astype(str).str.contains(filtro_predio, case=False, na=False, regex=False)
                ]

    total_registros_tabla = len(df_tabla_filtrada)

    if not df_tabla_filtrada.empty and "etapa" in df_tabla_filtrada.columns:
        etapa_serie_limpia = df_tabla_filtrada["etapa"].astype(str).str.strip().str.lower()
        total_etapa_1 = int(etapa_serie_limpia.isin(["1", "etapa 1"]).sum())
        total_etapa_2 = int(etapa_serie_limpia.isin(["2", "etapa 2"]).sum())
    else:
        total_etapa_1 = 0
        total_etapa_2 = 0

    k_col1, k_col2, k_col3 = st.columns(3)

    with k_col1:
        st.markdown(
            render_metric_card("Total Registros (1 y 2)", f"{total_registros_tabla:,}", "fa-solid fa-table-list", "#0284c7"),
            unsafe_allow_html=True,
        )

    with k_col2:
        st.markdown(
            render_metric_card("Etapa 1", f"{total_etapa_1:,}", "fa-solid fa-circle-dot", "#ca8a04"),
            unsafe_allow_html=True,
        )

    with k_col3:
        st.markdown(
            render_metric_card("Etapa 2", f"{total_etapa_2:,}", "fa-solid fa-circle-dot", "#16a34a"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            "<p class='section-title'>🗺️ Mapa de Registros — 🟡 Etapa 1 (Amarillo) | 🟢 Etapa 2 (Verde)</p>",
            unsafe_allow_html=True,
        )

        df_mapa_tabla = (
            df_tabla_filtrada.dropna(subset=["lat_calc", "lon_calc"])
            if not df_tabla_filtrada.empty and "lat_calc" in df_tabla_filtrada.columns
            else df_tabla_filtrada.iloc[0:0]
        )

        if not df_mapa_tabla.empty:
            m_lat_t = float(df_mapa_tabla["lat_calc"].mean())
            m_lon_t = float(df_mapa_tabla["lon_calc"].mean())
            if math.isnan(m_lat_t) or math.isnan(m_lon_t):
                m_lat_t, m_lon_t = 21.8853, -102.2916
        else:
            m_lat_t, m_lon_t = 21.8853, -102.2916

        mapa_tabla_tab = folium.Map(
            location=[m_lat_t, m_lon_t], zoom_start=12, tiles=None, prefer_canvas=True
        )
        agregar_capas_base(mapa_tabla_tab)

        if gdf_colonias is not None and not gdf_colonias.empty:
            folium.GeoJson(
                gdf_colonias,
                name="Polígonos de Colonias",
                style_function=lambda x: {
                    "fillColor": AZUL_TEXTO,
                    "color": AZUL_TEXTO,
                    "weight": 1.2,
                    "fillOpacity": 0.08,
                },
                highlight_function=lambda x: {
                    "fillColor": THEME["pol_hi_fill"],
                    "color": THEME["pol_hi_line"],
                    "weight": 2.5,
                    "fillOpacity": 0.28,
                },
                tooltip=folium.GeoJsonTooltip(
                    fields=["Col_atl", "Sector", "Distrito"],
                    aliases=["Colonia:", "Sector:", "Distrito:"],
                    style=(
                        f"background-color: {THEME['popup_bg']}; color: {THEME['popup_text']}; "
                        f"border: 1px solid {THEME['popup_border']}; "
                        "font-size: 11px; padding: 6px; border-radius: 4px;"
                    ),
                ),
            ).add_to(mapa_tabla_tab)

        for _, row in df_mapa_tabla.iterrows():
            lat_val = float(row["lat_calc"])
            lon_val = float(row["lon_calc"])
            etapa_val = str(row.get("etapa", "")).strip().lower()
            color_punto = "#eab308" if etapa_val in ["1", "etapa 1"] else "#22c55e"

            popup_html = f"""
            <div style="font-size: 11px; line-height: 1.4; color: {THEME['popup_text']};">
                <b>Cliente:</b> {row.get("Nombre", "N/A")}<br>
                <b>Predio:</b> {row.get("Predio_Viv", "N/A")}<br>
                <b>Serie:</b> {row.get("_Serie", "N/A")}<br>
                <b>Medidor:</b> {row.get("Medidor", "N/A")}<br>
                <b>Colonia:</b> {row.get("Colonia", "N/A")}<br>
                <b>Etapa:</b> {row.get("etapa", "N/A")}
            </div>
            """
            folium.CircleMarker(
                location=[lat_val, lon_val],
                radius=3.5,
                color=color_punto,
                fill=True,
                fill_color=color_punto,
                fill_opacity=0.85,
                popup=folium.Popup(popup_html, max_width=250),
            ).add_to(mapa_tabla_tab)

        folium.LayerControl(position="topleft").add_to(mapa_tabla_tab)
        render_st_folium_seguro(
            mapa_tabla_tab,
            width=700,
            height=350,
            key=f"mapa_usuarios_miaa_conmedidor_geom_final_{len(df_mapa_tabla)}",
        )
        del mapa_tabla_tab

    st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

    if total_registros_tabla > 0:
        TAMANO_PAGINA_BD = 10
        total_paginas_bd = math.ceil(total_registros_tabla / TAMANO_PAGINA_BD)

        col_p_bd1, col_p_bd2 = st.columns([2, 1])
        with col_p_bd1:
            pagina_actual_bd = st.selectbox(
                f"Seleccionar Hoja / Página (Total registros filtrados: {total_registros_tabla:,})",
                options=list(range(1, total_paginas_bd + 1)),
                format_func=lambda x: f"Hoja {x} de {total_paginas_bd} (Registros {(x-1)*TAMANO_PAGINA_BD + 1} al {min(x*TAMANO_PAGINA_BD, total_registros_tabla)})",
                key="select_pagina_bd_completa",
            )
        with col_p_bd2:
            st.markdown(
                f"<div style='margin-top: 28px; font-size: 13px; color: {THEME['tab_active_text']}; font-weight: bold;'>Mostrando 10 por hoja</div>",
                unsafe_allow_html=True,
            )

        inicio_idx_bd = (pagina_actual_bd - 1) * TAMANO_PAGINA_BD
        fin_idx_bd = inicio_idx_bd + TAMANO_PAGINA_BD
        df_clean_cols = df_tabla_filtrada.loc[:, ~df_tabla_filtrada.columns.duplicated()]
        st.dataframe(
            df_clean_cols.iloc[inicio_idx_bd:fin_idx_bd],
            use_container_width=True,
            height=350,
            hide_index=True,
        )
        del df_clean_cols
    else:
        st.info("No se encontraron registros en la base de datos con los filtros aplicados.")

# ------------------------------------------------------------------------------
# SECCIÓN 15 PESTAÑA: REGISTRO DE INSTALACIONES INTERNO (Google Sheets)
# ------------------------------------------------------------------------------
with tab_sheets_interno:
    df_sheets_interno = cargar_google_sheets_interno()

    st.markdown(
        "<p class='section-title-xl'>📑 Registro de Instalaciones Interno (Google Sheets)</p>",
        unsafe_allow_html=True,
    )

    if not df_sheets_interno.empty:
        df_sheets_interno.columns = [str(c).strip() for c in df_sheets_interno.columns]
        cols_lower = {c.lower(): c for c in df_sheets_interno.columns}

        col_fecha_sheets = cols_lower.get("fecha de instalacion", cols_lower.get("fecha", None))
        col_inst_sheets = cols_lower.get("instalados", None)
        col_cuadro_sheets = cols_lower.get("cuadro", None)
        col_reg_sheets = cols_lower.get("registro", None)
        col_ret_sheets = cols_lower.get("retirados", None)
        col_sin_sheets = cols_lower.get("sin medidor", cols_lower.get("sin_medidor", None))

        if col_fecha_sheets and col_fecha_sheets in df_sheets_interno.columns:
            fecha_dt_sheets = pd.to_datetime(
                df_sheets_interno[col_fecha_sheets], dayfirst=True, errors="coerce"
            )
        else:
            fecha_dt_sheets = pd.Series(pd.NaT, index=df_sheets_interno.index)

        for col_name in [col_inst_sheets, col_cuadro_sheets, col_reg_sheets, col_ret_sheets, col_sin_sheets]:
            if col_name and col_name in df_sheets_interno.columns:
                df_sheets_interno[col_name] = pd.to_numeric(
                    df_sheets_interno[col_name].astype(str).str.replace(",", ""),
                    errors="coerce",
                ).fillna(0)

        if col_inst_sheets and col_inst_sheets in df_sheets_interno.columns:
            total_medidores_sheets = int(df_sheets_interno[col_inst_sheets].sum())
            df_con_instalacion = df_sheets_interno[df_sheets_interno[col_inst_sheets] > 0]

            if not df_con_instalacion.empty:
                promedio_diario = round(float(df_con_instalacion[col_inst_sheets].mean()), 1)
                max_diario = int(df_con_instalacion[col_inst_sheets].max())
                min_diario = int(df_con_instalacion[col_inst_sheets].min())
            else:
                promedio_diario = 0.0
                max_diario = 0
                min_diario = 0
            del df_con_instalacion
        else:
            total_medidores_sheets = 0
            promedio_diario = 0.0
            max_diario = 0
            min_diario = 0

        k_s1, k_s2, k_s3, k_s4 = st.columns(4)

        with k_s1:
            st.markdown(
                render_metric_card("Medidores Instalados", f"{total_medidores_sheets:,}", "fa-solid fa-gauge", "#0284c7"),
                unsafe_allow_html=True,
            )

        with k_s2:
            st.markdown(
                render_metric_card("Promedio Diario", f"{promedio_diario:,.1f}", "fa-solid fa-chart-line", "#16a34a"),
                unsafe_allow_html=True,
            )

        with k_s3:
            st.markdown(
                render_metric_card("Máximo en un Día", f"{max_diario:,}", "fa-solid fa-arrow-trend-up", "#d97706"),
                unsafe_allow_html=True,
            )

        with k_s4:
            st.markdown(
                render_metric_card("Mínimo en un Día", f"{min_diario:,}", "fa-solid fa-arrow-trend-down", "#e11d48"),
                unsafe_allow_html=True,
            )

        st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            df_sheets_plot = df_sheets_interno.copy()
            df_sheets_plot["_fecha_dt_s"] = fecha_dt_sheets
            render_grafico_barras_calendario(
                df_sheets_plot,
                col_fecha_dt="_fecha_dt_s",
                col_valor=col_inst_sheets,
                titulo="Instalaciones por Día",
                key_prefix="sheets_cal",
                height=280,
            )
            del df_sheets_plot

        st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

        g_col1, g_col2, g_col3 = st.columns(3)

        with g_col1:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Instalaciones por Mes</p>",
                    unsafe_allow_html=True,
                )
                if not fecha_dt_sheets.isna().all() and col_inst_sheets:
                    valid_f = fecha_dt_sheets.dropna()
                    periodos_s = valid_f.dt.to_period("M")
                    vals_s = pd.to_numeric(df_sheets_interno.loc[valid_f.index, col_inst_sheets], errors="coerce").fillna(0)
                    df_mes_group = (
                        vals_s.groupby(periodos_s)
                        .sum()
                        .rename_axis("Periodo")
                        .reset_index(name="Cantidad")
                    )
                    df_mes_group = df_mes_group[df_mes_group["Cantidad"] > 0].sort_values(by="Periodo")

                    meses_es = {
                        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
                        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
                        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
                    }
                    df_mes_group["Mes"] = df_mes_group["Periodo"].apply(lambda x: f"{meses_es[x.month]} {x.year}")

                    colores_barras_mes = [THEME["bar_even"], THEME["bar_odd"]] * ((len(df_mes_group) // 2) + 1)
                    max_cant_mes = int(df_mes_group["Cantidad"].max()) if not df_mes_group.empty else 10

                    fig_mes_h_sheets = px.bar(
                        df_mes_group,
                        x="Cantidad",
                        y="Mes",
                        orientation="h",
                        text="Cantidad",
                        color="Mes",
                        color_discrete_sequence=colores_barras_mes,
                    )
                    fig_mes_h_sheets.update_traces(
                        textposition="outside",
                        textfont_size=10,
                        textfont_color=THEME["plotly_font"],
                    )
                    aplicar_estilo_plotly(
                        fig_mes_h_sheets,
                        margin=dict(t=10, b=5, l=5, r=30),
                        height=280,
                        xaxis=dict(
                            showgrid=False,
                            showticklabels=False,
                            title=None,
                            range=[0, max_cant_mes * 1.25],
                        ),
                        yaxis=dict(
                            showgrid=False,
                            title=None,
                            tickfont=dict(size=10, color=THEME["plotly_font"]),
                            categoryorder="array",
                            categoryarray=df_mes_group["Mes"].tolist(),
                        ),
                        showlegend=False,
                    )
                    st.plotly_chart(
                        fig_mes_h_sheets,
                        use_container_width=True,
                        key=f"sheets_instalaciones_mes_{THEME['modo']}",
                    )
                    del df_mes_group
                else:
                    st.info("No hay datos de fechas válidos para agrupar por mes.")

        with g_col2:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Medidores en Cuadro vs Registro</p>",
                    unsafe_allow_html=True,
                )
                if col_cuadro_sheets and col_reg_sheets:
                    df_pie_cr = pd.DataFrame({
                        "Tipo": ["Cuadro", "Registro"],
                        "Cantidad": [
                            float(df_sheets_interno[col_cuadro_sheets].sum()),
                            float(df_sheets_interno[col_reg_sheets].sum()),
                        ],
                    })
                    fig_pie_cr = px.pie(
                        df_pie_cr,
                        names="Tipo",
                        values="Cantidad",
                        hole=0.5,
                        color="Tipo",
                        color_discrete_map={
                            "Cuadro": AZUL_TEXTO,
                            "Registro": "#f43f5e" if ES_OSCURO else "#db2777",
                        },
                    )
                    fig_pie_cr.update_traces(
                        textinfo="value+percent", textfont=dict(size=11, color=THEME["plotly_font"])
                    )
                    aplicar_estilo_plotly(
                        fig_pie_cr,
                        margin=dict(t=20, b=5, l=5, r=5),
                        height=280,
                        legend=dict(orientation="h", y=-0.1, x=0, font=dict(color=THEME["plotly_font"])),
                    )
                    st.plotly_chart(
                        fig_pie_cr,
                        use_container_width=True,
                        key=f"sheets_pie_cuadro_reg_{THEME['modo']}",
                    )
                    del df_pie_cr

        with g_col3:
            with st.container(border=True):
                st.markdown(
                    "<p class='section-title'>Evolución de Rompimiento / Retirados y Sin Medidor</p>",
                    unsafe_allow_html=True,
                )
                if col_fecha_sheets and col_ret_sheets and col_sin_sheets:
                    fig_ret_sin = px.bar(
                        df_sheets_interno,
                        x=col_fecha_sheets,
                        y=[col_ret_sheets, col_sin_sheets],
                        barmode="group",
                        color_discrete_map={
                            col_ret_sheets: "#f59e0b" if ES_OSCURO else "#d97706",
                            col_sin_sheets: "#f43f5e" if ES_OSCURO else "#e11d48",
                        },
                    )
                    fig_ret_sin.for_each_trace(
                        lambda t: t.update(
                            name="Retirados" if t.name == col_ret_sheets else "Sin Medidor"
                        )
                    )
                    aplicar_estilo_plotly(
                        fig_ret_sin,
                        margin=dict(t=20, b=5, l=5, r=5),
                        height=280,
                        xaxis_title=None,
                        yaxis_title=None,
                        yaxis=dict(gridcolor=THEME["plotly_grid"]),
                        legend=dict(orientation="h", y=1.1, x=0, font=dict(color=THEME["plotly_font"])),
                    )
                    st.plotly_chart(
                        fig_ret_sin,
                        use_container_width=True,
                        key=f"sheets_retirados_sin_{THEME['modo']}",
                    )
                else:
                    st.info("No se encontraron las columnas 'Retirados' o 'sin medidor' en el archivo.")

        st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                "<p style='font-size:13px; font-weight:bold; margin-bottom:8px;'>📋 Tabla de Datos - Google Sheets (Instalaciones)</p>",
                unsafe_allow_html=True,
            )

            columnas_deseadas = [
                col_fecha_sheets,
                col_inst_sheets,
                col_cuadro_sheets,
                col_reg_sheets,
                col_ret_sheets,
                col_sin_sheets,
            ]
            cols_existentes = [
                c for c in columnas_deseadas if c and c in df_sheets_interno.columns
            ]
            st.dataframe(df_sheets_interno[cols_existentes], use_container_width=True, height=320)
    else:
        st.warning(
            "No se pudo cargar la información de la hoja 'Instalaciones' del archivo de Google Sheets."
        )

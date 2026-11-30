import base64
import json
import os
import time
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter

# ---------- Configuración de la página ----------
st.set_page_config(
    page_title="Ferreindustrias S.A.C.",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLOR_FONDO = "#0E1117"
AMARILLO = "#FFC800"
def bloque_html(html, alto):
    """Muestra HTML con JavaScript dentro de un marco (st.iframe en Streamlit nuevo)."""
    html = html.strip()
    if hasattr(st, "iframe"):
        st.iframe(html, height=alto)
    else:
        import streamlit.components.v1 as components
        components.html(html, height=alto)

@st.cache_data
def a_base64(ruta, blur=0, oscuro=0.0, version=0):
    img = Image.open(ruta).convert("RGB")
    img.thumbnail((1920, 1080))
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
    if oscuro:
        img = ImageEnhance.Brightness(img).enhance(1 - oscuro)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=78)
    return base64.b64encode(buf.getvalue()).decode()


# ---------- Quitar la barra superior y el botón "Deploy/Desplegar" ----------
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;500&display=swap');
  @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif&display=swap');

  [data-testid="stMainBlockContainer"] h1 {
      font-family: 'Instrument Serif', 'Cormorant Garamond', Georgia, serif !important;
      font-weight: 400 !important;
      font-size: clamp(2.6rem, 3.4vw, 4.2rem) !important;
      line-height: 1.05 !important;
      letter-spacing: 0 !important;
  }
  [data-testid="stHeader"] { background: transparent !important; }
  [data-testid="stToolbarActions"],
  [data-testid="stAppDeployButton"],
  [data-testid="stMainMenu"],
  [data-testid="stDecoration"],
  [data-testid="stStatusWidget"],
  #MainMenu, footer { display: none !important; }

  html, body { overflow-x: hidden; }
  .block-container { padding-top: 1.2rem; }
    /* Sube todo: oculta los bloques vacíos que solo contienen estilos */
  [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style:only-child),
  [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > p:only-child > style:only-child) {
      display: none !important;
  }
  [data-testid="stMainBlockContainer"] { padding-top: 2.5rem !important; }
  [data-testid="stMainBlockContainer"] h1 { padding-top: 0 !important; }
</style>
""", unsafe_allow_html=True)


# ---------- Portada ----------
def archivo_base64(ruta):
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode()


if "entrado" not in st.session_state:
    st.session_state.entrado = False

if not st.session_state.entrado:
    logo_b64 = archivo_base64("logo.png")

    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600&display=swap');

          [data-testid="stApp"],
          [data-testid="stAppViewContainer"],
          [data-testid="stMain"] { background: transparent !important; }

          .fondo-portada {
              position: fixed; inset: 0; width: 100vw; height: 100vh;
              z-index: -1; overflow: hidden; background: #000;
              animation: fondoEntra 2.4s ease-out .2s both;
          }
          @keyframes fondoEntra { from { opacity: 0; } to { opacity: 1; } }
          .fondo-portada video {
              position: absolute; inset: 0; width: 100%; height: 100%;
              object-fit: cover; filter: none;
              animation: videoZoom 7s ease-out .2s both;
          }
          @keyframes videoZoom { from { transform: scale(1.08); } to { transform: scale(1); } }

          /* Velo permanente: oscuro a la izquierda, sin sombra a la derecha */
          .fondo-portada::after {
              content: ""; position: absolute; inset: 0; z-index: 2; pointer-events: none;
              background: linear-gradient(90deg,
                  rgba(0,0,0,.78) 0%, rgba(0,0,0,.55) 25%,
                  rgba(0,0,0,.18) 48%, rgba(0,0,0,0) 62%);
          }

          [data-testid="stMainBlockContainer"] {
              position: relative; z-index: 1;
              max-width: none !important;
              padding: 42vh clamp(32px, 6vw, 140px) 0 clamp(32px, 6vw, 140px) !important;
          }

          /* El grupo (logo + títulos + botón) mide lo que mide el título */
          .st-key-portada {
              width: fit-content !important;
              max-width: 100%;
              align-self: flex-start;
          }

          /* Logo plano, sin 3D */
          .logo-izq img { width: clamp(150px, 11vw, 300px); border-radius: 12px; }

          .titulo-portada {
              font-family: 'Instrument Serif', 'Cormorant Garamond', Georgia, serif;
              font-size: clamp(40px, 4.2vw, 110px);
              font-weight: 400; line-height: 1.05; color: #fff;
              margin: 20px 0 10px;
              white-space: nowrap; width: max-content;
              text-shadow: 0 2px 24px rgba(0,0,0,.35);
          }
          /* El subtítulo no estira el grupo: solo el título decide el ancho */
          .sub-portada {
              font-family: 'Inter', 'Segoe UI', sans-serif;
              font-size: clamp(14px, 1.1vw, 26px);
              color: rgba(255,255,255,.9); margin-bottom: 26px;
              width: 0; min-width: 100%;
          }

          /* Botón: ocupa todo el ancho del título, sin relleno, contorno amarillo con brillo */
          .st-key-btn_entrar,
          .st-key-btn_entrar .stButton { width: 100% !important; }
          .st-key-btn_entrar button {
              width: 100% !important;
              background: transparent !important;
              border: 2px solid #FFC800 !important;
              border-radius: 999px;
              padding: 0.7rem 2.4rem;
              font-weight: 600; letter-spacing: .15em;
              box-shadow:
                  0 0 8px rgba(255,200,0,.9),
                  0 0 22px rgba(255,200,0,.55),
                  inset 0 0 12px rgba(255,200,0,.35);
              transition: box-shadow .25s ease, transform .25s ease;
          }
          .st-key-btn_entrar button p { color: #ffffff !important; }
          .st-key-btn_entrar button:hover,
          .st-key-btn_entrar button:focus,
          .st-key-btn_entrar button:active {
              background: transparent !important;
              border-color: #FFC800 !important;
              box-shadow:
                  0 0 12px rgba(255,200,0,1),
                  0 0 34px rgba(255,200,0,.8),
                  inset 0 0 16px rgba(255,200,0,.5);
              transform: translateY(-2px);
          }

          @keyframes aparecer {
              from { opacity: 0; transform: translateY(24px); }
              to   { opacity: 1; transform: none; }
          }
          .logo-izq          { animation: aparecer 1.2s ease-out .3s both; }
          /* Efecto escritura: de izquierda a derecha, letra por letra, con borde suave tipo pincel */
@keyframes escribir {
    from { -webkit-mask-size: 0% 100%;   mask-size: 0% 100%; }
    to   { -webkit-mask-size: 120% 100%; mask-size: 120% 100%; }
}
.titulo-portada, .sub-portada {
    -webkit-mask-image: linear-gradient(90deg, #000 85%, transparent 100%);
    mask-image: linear-gradient(90deg, #000 85%, transparent 100%);
    -webkit-mask-repeat: no-repeat;   mask-repeat: no-repeat;
    -webkit-mask-position: left center; mask-position: left center;
    -webkit-mask-size: 120% 100%;     mask-size: 120% 100%;
}
.titulo-portada { padding-bottom: .12em; animation: escribir 2s   steps(20, end) .8s both; }
.sub-portada    {                        animation: escribir 2.6s steps(58, end) 2.9s both; }
          .st-key-btn_entrar { animation: aparecer 1.2s ease-out 5.5s both; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
<div class="fondo-portada">
  <video autoplay muted loop playsinline preload="auto">
    <source src="app/static/fondo.mp4" type="video/mp4">
  </video>
</div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="portada"):
        st.markdown(
            f"""
            <div class="logo-izq"><img src="data:image/png;base64,{logo_b64}"></div>
            <div class="titulo-portada">Aplicación Dashboard</div>
            <div class="sub-portada">Baja rotación de inventarios · Ferreindustrias Perú S.A.C.</div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Entrar", key="btn_entrar"):
            st.markdown(
                """
                <style>
                @keyframes salirPortada { to { opacity: 0; } }
                [data-testid="stMainBlockContainer"] {
                    animation: salirPortada 0.8s ease-in forwards;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            time.sleep(0.8)
            st.session_state.entrado = True
            st.session_state.recien_entrado = True
            st.rerun()

    st.stop()


# ---------- Aparición difuminada (cada vez que cambias de sección) ----------
def transicion_suave(clave):
    recien = st.session_state.pop("recien_entrado", False)
    cambio = st.session_state.get("ultima_seccion") != clave
    st.session_state.ultima_seccion = clave

    if not (recien or cambio):
        return  # al mover filtros no se repite la animación

    # Nombre distinto en cada transición: así el navegador reinicia la animación
    st.session_state.n_anim = st.session_state.get("n_anim", 0) + 1
    n = st.session_state.n_anim

    lateral = ""
    if recien:  # el lateral solo entra al venir de la portada
        lateral = f"""
        @keyframes lateral{n} {{
            from {{ opacity: 0; transform: translate3d(-24px, 0, 0); filter: blur(20px); }}
            to   {{ opacity: 1; transform: translate3d(0, 0, 0); filter: blur(0); }}
        }}
        [data-testid="stSidebarContent"] {{
            animation: lateral{n} 1.2s ease-out both;
        }}
        """

    st.markdown(
        f"""
        <style>
        @keyframes pagina{n} {{
            from {{ opacity: 0; transform: translate3d(0, 40px, 0); filter: blur(12px); }}
            to   {{ opacity: 1; transform: translate3d(0, 0, 0); filter: blur(0); }}
        }}
        [data-testid="stMainBlockContainer"] {{
            animation: pagina{n} 1.4s ease-out both;
        }}
        {lateral}
        </style>
        """,
        unsafe_allow_html=True,
    )
# ---------- Fin portada ----------

# =====================================================================
#  NUEVO DASHBOARD: BAJA ROTACIÓN DE INVENTARIOS (4 OBJETIVOS)
#  Todo se lee del Excel. Si cambias un número en el Excel y guardas,
#  la web se actualiza sola al recargar la página.
# =====================================================================
import openpyxl
import plotly.graph_objects as go

ARCHIVO_EXCEL = "Elaborado para Dashboard.xlsx"

# ---------- Colores ----------
PALETA = ["#FFC800", "#FF8A00", "#E5484D", "#3B82F6", "#22C55E",
          "#A855F7", "#14B8A6", "#94A3B8", "#F472B6"]
px.defaults.color_discrete_sequence = PALETA
COLOR_ESC = {"As-Is": "#E5484D", "Estándar": "#94A3B8", "To-Be": AMARILLO}
ORDEN_MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
               "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]


# ---------- Lectura del Excel ----------
@st.cache_data
def cargar_libro(version):
    """Lee todas las hojas y guarda cada celda con valor: {'OBJ2': {'K2': ...}}."""
    wb = openpyxl.load_workbook(ARCHIVO_EXCEL, data_only=True)
    libro = {}
    for ws in wb.worksheets:
        libro[ws.title.strip()] = {
            c.coordinate: c.value for fila in ws.iter_rows() for c in fila if c.value is not None
        }
    return libro


LIBRO = cargar_libro(os.path.getmtime(ARCHIVO_EXCEL))


def celda(hoja, ref, defecto=None):
    return LIBRO.get(hoja, {}).get(ref, defecto)


def numero(hoja, ref):
    try:
        return float(str(celda(hoja, ref)).replace(",", "."))
    except (TypeError, ValueError):
        return None


def tabla(hoja, fila_ini, fila_fin, columnas):
    """Arma una tabla. columnas = {"Nombre": "Letra"}. La 1.ª columna no puede estar vacía."""
    filas = []
    for f in range(fila_ini, fila_fin + 1):
        fila = {nombre: celda(hoja, f"{letra}{f}") for nombre, letra in columnas.items()}
        if fila[next(iter(columnas))] is not None:
            filas.append(fila)
    df = pd.DataFrame(filas)
    if "Mes" in df.columns:
        df["Mes"] = df["Mes"].astype(str).str.strip().str.capitalize()
    return df


def texto(valor, unidad):
    if valor is None:
        return "—"
    return f"{valor * 100:.1f}%" if unidad == "%" else f"{valor:.1f} días"


# ---------- Resumen de los 4 objetivos (ubicación de cada dato en el Excel) ----------
P = "Planteamiento"
OBJETIVOS = [
    {
        "n": 1, "corto": "Pronóstico de la demanda", "unidad": "%", "mejor": "mayor",
        "indicador": "Exactitud del pronóstico (FA = 1 − MAPE)",
        "herramienta": celda(P, "P9"), "motivo": celda(P, "J9"), "causa": celda(P, "L9"),
        "objetivo": celda("OBJ1", "C9"),
        "as_is": numero("OBJ1", "D53"), "estandar": numero("OBJ1", "D54"), "to_be": numero("OBJ1", "D55"),
        "conclusion": celda("OBJ1", "C72"), "recomendacion": celda("OBJ1", "C73"),
    },
    {
        "n": 2, "corto": "Duración del inventario", "unidad": "días", "mejor": "menor",
        "indicador": "Duración del inventario (días)",
        "herramienta": celda(P, "P13"), "motivo": celda(P, "J13"), "causa": celda(P, "L13"),
        "objetivo": celda("OBJ2", "K2"),
        "as_is": numero("OBJ2", "L84"), "estandar": numero("OBJ2", "F28"), "to_be": numero("OBJ2", "P84"),
        "conclusion": celda(P, "AF13"), "recomendacion": celda(P, "AI13"),
    },
    {
        "n": 3, "corto": "Exactitud de inventarios", "unidad": "%", "mejor": "mayor",
        "indicador": "Confiabilidad del inventario (1 − % error)",
        "herramienta": celda(P, "P17"), "motivo": celda(P, "J17"), "causa": celda(P, "L17"),
        "objetivo": celda(P, "R17"),
        "as_is": numero("OBJ3", "P52"), "estandar": numero("OBJ3", "M76"), "to_be": numero("OBJ3", "P223"),
        "conclusion": celda(P, "AF17"), "recomendacion": celda(P, "AI17"),
    },
    {
        "n": 4, "corto": "Cumplimiento de pedidos", "unidad": "%", "mejor": "mayor",
        "indicador": "Cumplimiento de pedidos (%)",
        "herramienta": "Programación de despachos (regla EDD)",
        "motivo": celda("OBJ4", "C2"), "causa": celda("OBJ4", "C3"),
        "objetivo": celda("OBJ4", "G1"),
        "as_is": numero("OBJ4", "D90"), "estandar": numero("OBJ4", "L67"), "to_be": numero("OBJ4", "F90"),
        "conclusion": celda("OBJ4", "B92"), "recomendacion": celda("OBJ4", "B56"),
    },
]

for o in OBJETIVOS:
    a, s, t = o["as_is"], o["estandar"], o["to_be"]
    o["cumple"] = (t >= s) if o["mejor"] == "mayor" else (t <= s)
    o["cierre"] = (t - a) / (s - a) * 100 if s != a else 100.0  # % de la brecha que se cerró


# ---------- Gráficos reutilizables ----------
def escala(valores, unidad):
    return [v * 100 for v in valores] if unidad == "%" else list(valores)


def grafico_tres_barras(o, alto=300):
    esc = ["As-Is", "Estándar", "To-Be"]
    vals = escala([o["as_is"], o["estandar"], o["to_be"]], o["unidad"])
    sufijo = "%" if o["unidad"] == "%" else " d"
    fig = go.Figure(go.Bar(
        x=esc, y=vals, marker_color=[COLOR_ESC[e] for e in esc],
        text=[f"{v:.1f}{sufijo}" for v in vals], textposition="outside",
    ))
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=30, b=10), showlegend=False,
                      yaxis=dict(range=[0, max(vals) * 1.25], title=o["unidad"]))
    return fig


def grafico_medidor(o):
    a, s, t = escala([o["as_is"], o["estandar"], o["to_be"]], o["unidad"])
    tope = 100 if o["unidad"] == "%" else max(a, s, t) * 1.3
    sube_bien = o["mejor"] == "mayor"
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta", value=t,
        number={"suffix": "%" if o["unidad"] == "%" else " días", "valueformat": ".1f"},
        delta={"reference": a, "valueformat": ".1f",
               "increasing": {"color": "#22C55E" if sube_bien else "#E5484D"},
               "decreasing": {"color": "#E5484D" if sube_bien else "#22C55E"}},
        gauge={"axis": {"range": [0, tope]}, "bar": {"color": AMARILLO},
               "steps": [{"range": [0, a], "color": "#3A1F24"}],
               "threshold": {"line": {"color": "#FFFFFF", "width": 4}, "value": s}},
        title={"text": "To-Be vs. As-Is (línea blanca = estándar)", "font": {"size": 14}},
    ))
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=60, b=10))
    return fig


def linea_estandar(fig, valor, texto_linea="Estándar"):
    fig.add_hline(y=valor, line_dash="dash", line_color=COLOR_ESC["Estándar"],
                  annotation_text=texto_linea, annotation_position="top left")
    return fig


def filtrar_meses(df, meses):
    d = df[df["Mes"].isin(meses)].copy()
    d["Mes"] = pd.Categorical(d["Mes"], categories=ORDEN_MESES, ordered=True)
    return d.sort_values("Mes")


# ---------- Estilos de las tarjetas ----------
st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background-color: #1A1D24;
        border-left: 5px solid #FFC800;
        padding: 12px 16px;
        border-radius: 8px;
    }
    [data-testid="stMetricValue"] { font-size: 1.5rem; }
    .ficha {
        background-color: #1A1D24; border-radius: 8px; padding: 12px 14px;
        height: 100%; border-top: 3px solid #FFC800;
    }
    .ficha small { color: #9AA0A6; text-transform: uppercase; letter-spacing: 1px; font-size: 0.7rem; }
    .ficha p { margin: 4px 0 0 0; font-size: 0.95rem; }
    .etiqueta { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.8rem; font-weight: 600; }
    .ok  { background: #14532D; color: #86EFAC; }
    .no  { background: #4C1D1D; color: #FCA5A5; }
    </style>
    """,
    unsafe_allow_html=True,
)


def ficha(titulo, contenido):
    st.markdown(f'<div class="ficha"><small>{titulo}</small><p>{contenido}</p></div>',
                unsafe_allow_html=True)


def etiqueta_cumple(o):
    if o["cumple"]:
        return '<span class="etiqueta ok">Cumple el estándar</span>'
    return '<span class="etiqueta no">Aún no llega al estándar</span>'

st.markdown("""
<style>
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0B0E14 0%, #10141C 100%) !important;
  border-right: 1px solid rgba(255,200,0,.22);
}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
  color: #FFC800 !important; letter-spacing: .32em; text-transform: uppercase;
  font-size: .72rem !important; font-weight: 700;
}

/* ---- Índice: ruta con nodos hexagonales ---- */
[data-testid="stSidebar"] [data-testid="stRadioGroup"] {
  position: relative; display: flex; flex-direction: column; align-items: stretch;
  gap: 0; counter-reset: idx; margin-top: 6px;
}
[data-testid="stSidebar"] [data-testid="stRadioGroup"]::before {
  content: ""; position: absolute; left: 15px; top: 20px; bottom: 20px; width: 2px;
  background: linear-gradient(180deg, rgba(255,200,0,.9), rgba(255,200,0,.15));
}
[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div { width: 100% !important; }

[data-testid="stSidebar"] [data-testid="stRadioOption"] {
  counter-increment: idx;
  position: relative; z-index: 1;
  display: flex !important; align-items: center;
  width: 100%; height: 40px; padding: 0 0 0 48px; margin: 0; cursor: pointer;
  background: transparent;
  transition: background .35s ease;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child { display: none !important; }

/* hexágono: borde dorado (capa de fuera) */
[data-testid="stSidebar"] [data-testid="stRadioOption"]::before {
  content: ""; position: absolute; left: 0; top: 50%; width: 32px; height: 32px;
  transform: translateY(-50%); background: #FFC800;
  clip-path: polygon(25% 4%, 75% 4%, 100% 50%, 75% 96%, 25% 96%, 0 50%);
}
/* hexágono: interior oscuro con el número */
[data-testid="stSidebar"] [data-testid="stRadioOption"]::after {
  content: counter(idx); position: absolute; left: 2px; top: 50%; width: 28px; height: 28px;
  transform: translateY(-50%); display: grid; place-items: center;
  background: #0E1218; color: #FFC800; font-size: .72rem; font-weight: 700;
  clip-path: polygon(25% 4%, 75% 4%, 100% 50%, 75% 96%, 25% 96%, 0 50%);
  transition: background .3s ease, color .3s ease;
}

/* texto */
[data-testid="stSidebar"] [data-testid="stRadioOption"] p {
  color: #CFCABF !important; margin: 0; transition: color .3s ease;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover p { color: #FFFFFF !important; }
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover::after { background: #1B2230; }

/* seleccionado: nodo dorado con brillo y línea fina bajo el texto */
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
  background:
    radial-gradient(circle at 16px 50%, rgba(255,200,0,.35), transparent 21px),
    linear-gradient(90deg, #FFC800, transparent) no-repeat 48px calc(100% - 4px) / calc(100% - 48px) 1px;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]::before {
  background: linear-gradient(135deg, #FFE98A, #FFC800 50%, #D99A00);
  animation: nodo .5s ease-out;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]::after {
  background: transparent; color: #0E1117; animation: nodo .5s ease-out;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p {
  color: #FFC800 !important; font-weight: 700; letter-spacing: .02em;
}
@keyframes nodo {
  0%   { transform: translateY(-50%) scale(.7); }
  60%  { transform: translateY(-50%) scale(1.18); }
  100% { transform: translateY(-50%) scale(1); }
}
</style>
""", unsafe_allow_html=True)

# ---------- Barra lateral: logo e índice ----------
st.sidebar.image("logo.png")
st.sidebar.title("Ferreindustrias S.A.C.")
SECCIONES = ["Carátula", "Empresa", "EOP", "EPR", "Base de datos", "Planteamiento",
             "Dashboard general"] + [f"Objetivo {o['n']}" for o in OBJETIVOS] + \
            ["Semaforización", "Flujo de caja", "Conclusiones y recomendaciones"]
seccion = st.sidebar.radio("Índice", SECCIONES, key="seccion_radio")
transicion_suave(seccion)

# Filtro de meses (solo para los objetivos 2, 3 y 4)
meses_elegidos = ORDEN_MESES
if seccion in ("Objetivo 2", "Objetivo 3", "Objetivo 4"):
    with st.sidebar:
        st.divider()
        st.subheader("Filtros")
        desde, hasta = st.select_slider("Meses", options=ORDEN_MESES,
                                        value=(ORDEN_MESES[0], ORDEN_MESES[-1]))
        meses_elegidos = ORDEN_MESES[ORDEN_MESES.index(desde): ORDEN_MESES.index(hasta) + 1]


# ---------- Cabecera común de cada objetivo ----------
def cabecera_objetivo(o):
    banner(f"Objetivo {o['n']}: {o['corto']}")
    st.markdown(etiqueta_cumple(o), unsafe_allow_html=True)
    st.caption(o["objetivo"])

    c1, c2, c3, c4 = st.columns(4)
    with c1: ficha("Motivo", o["motivo"])
    with c2: ficha("Causa raíz", o["causa"])
    with c3: ficha("Herramienta", o["herramienta"])
    with c4: ficha("Indicador", o["indicador"])
    st.write("")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("As-Is (actual)", texto(o["as_is"], o["unidad"]))
    m2.metric("Estándar (meta)", texto(o["estandar"], o["unidad"]))
    dif = o["to_be"] - o["as_is"]
    dif_txt = f"{dif * 100:+.1f} pp" if o["unidad"] == "%" else f"{dif:+.1f} días"
    m3.metric("To-Be (con la mejora)", texto(o["to_be"], o["unidad"]), dif_txt,
              delta_color="normal" if o["mejor"] == "mayor" else "inverse")
    m4.metric("Brecha cerrada", f"{min(o['cierre'], 100):.0f}%")

    g1, g2 = st.columns(2)
    with g1:
        st.subheader("As-Is vs. Estándar vs. To-Be")
        st.plotly_chart(grafico_tres_barras(o), width="stretch", key=f"barras{o['n']}")
    with g2:
        st.subheader("Avance del indicador")
        st.plotly_chart(grafico_medidor(o), width="stretch", key=f"medidor{o['n']}")


def pie_objetivo(o):
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Conclusión")
        st.success(o["conclusion"] or "—")
    with c2:
        st.subheader("Recomendación" if o["n"] != 4 else "Propuesta")
        st.info(o["recomendacion"] or "—")


def ver_tabla(df, nombre):
    with st.expander("Ver los datos de esta tabla"):
        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button("Descargar (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"{nombre}.csv", mime="text/csv", key=f"dl_{nombre}")


def calculo_objetivo(n):
    """Sección '¿Cómo se calculó?': fórmulas y ejemplos con los datos reales del Excel."""
    f0 = lambda x: f"{x:,.0f}"
    f1 = lambda x: f"{x:,.1f}"
    f2 = lambda x: f"{x:,.2f}"
    p1 = lambda x: f"{x * 100:.1f}%"
    pbar = '<span style="text-decoration:overline">p</span>'
    o = OBJETIVOS[n - 1]
    pasos, nota = [], ""

    try:
        if n == 1:
            H = "OBJ 1 PRONOSTCS"
            w1, w2, w3 = numero(H, "C4"), numero(H, "D4"), numero(H, "E4")
            alfa = numero(H, "C5")
            d1, d2, d3, real = (numero(H, c) for c in ("C10", "C11", "C12", "C13"))
            pron = w1 * d1 + w2 * d2 + w3 * d3
            ape = abs(real - pron) / real
            mape_as, mape_to = numero("OBJ1", "C19"), numero("OBJ1", "I41")
            elegidos = " · ".join(
                f"{celda('OBJ1', f'B{r}')}: <b>{celda('OBJ1', f'H{r}')}</b> ({p1(numero('OBJ1', f'I{r}'))})"
                for r in (38, 39, 40))
            pasos = [
                ("Medir el error de cada pronóstico",
                 "<b>MAPE</b> = promedio de ( |Demanda real − Pronóstico| ÷ Demanda real )",
                 "Se compara lo que se pronosticó con lo que realmente se vendió, mes a mes, de abril a diciembre "
                 "(los modelos necesitan tres meses previos). Cuanto menor es el MAPE, mejor es el pronóstico.",
                 f"Pintura, abril, modelo PMP: pronóstico = {w1:g}×{d1:g} + {w2:g}×{d2:g} + {w3:g}×{d3:g} = <b>{pron:g}</b> "
                 f"· real = {real:g} · error = |{real:g} − {pron:g}| ÷ {real:g} = <b>{ape * 100:.1f}%</b>"),
                ("Convertir el error en exactitud",
                 "<b>FA</b> = 1 − MAPE",
                 f"La exactitud del pronóstico (Forecast Accuracy) es el indicador del objetivo. "
                 f"El estándar exige FA ≥ {p1(o['estandar'])}, es decir, un MAPE de hasta {p1(1 - o['estandar'])}.",
                 f"Hoy, con el promedio móvil simple de 3 meses (PMS): MAPE = {p1(mape_as)} → "
                 f"FA = 1 − {mape_as:.3f} = <b>{p1(o['as_is'])}</b>"),
                ("Probar cinco modelos y elegir el mejor de cada producto",
                 "<b>Modelo elegido</b> = el de menor MAPE",
                 f"Se comparan: promedio móvil simple (PMS, 3 meses), promedio móvil ponderado (PMP, pesos "
                 f"{w1:g} / {w2:g} / {w3:g}), suavización exponencial simple (SES, α = {alfa:g}), regresión lineal y "
                 f"estacional (m = 2).",
                 f"Modelo ganador y su MAPE: {elegidos}"),
                ("Resultado con el mejor modelo (To-Be)",
                 "<b>FA</b> To-Be = 1 − MAPE promedio de los modelos elegidos",
                 f"Estándar: {p1(o['estandar'])}. Brecha que aún falta: "
                 f"{max(0, (o['estandar'] - o['to_be']) * 100):.1f} puntos.",
                 f"MAPE promedio = {p1(mape_to)} → FA = <b>{p1(o['to_be'])}</b> "
                 f"(antes {p1(o['as_is'])}: mejora de <b>{(o['to_be'] - o['as_is']) * 100:.1f} puntos</b>)"),
            ]
            nota = ("Cada modelo se evalúa con la demanda real de abril a diciembre y, para cada producto, "
                    "se elige el que comete menos error.")

        elif n == 2:
            Ginv, Vent, Dur, Brecha, Imp = (numero("OBJ2", c) for c in ("G13", "I13", "K13", "M13", "O13"))
            D, S, Hc, Q, lote, cu = (numero("OBJ2", c) for c in ("G59", "G60", "G62", "G65", "G64", "G61"))
            otros = " · ".join(
                f"{str(celda('OBJ2', nm)).capitalize()}: lote {f0(numero('OBJ2', a))} → <b>{f0(numero('OBJ2', b))}</b>"
                for nm, a, b in (("F57", "G64", "G65"), ("J57", "K64", "K65"), ("N57", "O64", "O65")))
            pasos = [
                ("Medir cuántos días dura el inventario",
                 "<b>Duración</b> (días) = Inventario final ÷ Ventas promedio × 30",
                 f"Indica para cuántos días alcanza lo que hay en almacén. El estándar de la empresa es de "
                 f"{f0(o['estandar'])} días.",
                 f"Enero: {f2(Ginv)} ÷ {f0(Vent)} × 30 = <b>{f1(Dur)} días</b>"),
                ("Valorizar el exceso en soles",
                 "<b>Brecha</b> = Duración − 30 &nbsp;·&nbsp; <b>Impacto</b> = Inventario × Brecha ÷ Duración",
                 "La brecha son los días que sobran respecto al estándar; el impacto convierte ese exceso de "
                 "inventario en soles.",
                 f"Enero: brecha = {f1(Dur)} − 30 = {f1(Brecha)} días → impacto = {f2(Ginv)} × {f1(Brecha)} ÷ "
                 f"{f1(Dur)} = <b>S/ {f0(Imp)}</b>. En todo el año: {f1(o['as_is'])} días en promedio "
                 f"y S/ {f0(numero('OBJ2', 'O25'))}"),
                ("Calcular el lote óptimo de compra (EOQ)",
                 "<b>EOQ</b> = √( 2 · D · S ÷ H )",
                 f"D = demanda anual, S = costo por pedido (S/ {f0(S)}) y H = costo de mantener una unidad "
                 f"(15 % de su costo). Se aplicó a las tres categorías críticas.",
                 f"Pintura: D = {f0(D)} · S = {f0(S)} · H = 15 % × {f2(cu)} = {f2(Hc)} → EOQ = "
                 f"√(2 × {f0(D)} × {f0(S)} ÷ {f2(Hc)}) = <b>{f0(Q)} unidades</b> (lote actual: {f0(lote)}). "
                 f"<br>Todas las categorías — {otros}"),
                ("Resultado: menos días de inventario",
                 "<b>Mejora</b> = Duración actual − Duración con EOQ",
                 "Al comprar el lote óptimo, el inventario final baja y alcanza para menos días.",
                 f"Promedio anual: {f1(o['as_is'])} − {f1(o['to_be'])} = <b>{f1(o['as_is'] - o['to_be'])} días menos</b> "
                 f"(estándar {f0(o['estandar'])} días: aún {f1(max(0, o['to_be'] - o['estandar']))} días por encima)"),
            ]
            nota = (f"Supuestos del cálculo: costo por pedido de S/ {f0(S)} y costo de mantener igual al 15 % del "
                    f"costo unitario, ambos tomados del Excel.")

        elif n == 3:
            igv, cp = numero("OBJ3", "P3"), numero("OBJ3", "H6")
            u1, u2, u3, vsis = (numero("OBJ3", c) for c in ("H10", "J10", "L10", "N10"))
            reg, fis, dif, err, conf = (numero("OBJ3", c) for c in ("H40", "J40", "L40", "N40", "P40"))
            rr, ff, dd, ee = (numero("OBJ3", c) for c in ("H222", "J222", "L222", "N222"))
            inv = numero("OBJ3", "P114")
            comp = " · ".join(f"{celda('OBJ3', f'F{r}')} S/ {f0(numero('OBJ3', f'P{r}'))}" for r in range(109, 114))
            pasos = [
                ("Valorizar el inventario en soles",
                 "<b>Valor</b> = Σ ( unidades × costo sin IGV ) &nbsp;·&nbsp; costo = precio ÷ 1.18",
                 "Lo que dice el sistema y lo que se cuenta físicamente se valoran con el mismo costo, "
                 "para poder compararlos en soles.",
                 f"Pintura: S/ {f0(cp * igv)} ÷ {igv:g} = S/ {f2(cp)}. Enero según el sistema: {f0(u1)} de pintura, "
                 f"{f0(u2)} de cintillo y {f0(u3)} de llave = <b>S/ {f2(vsis)}</b>"),
                ("Comparar el sistema con el conteo físico",
                 "<b>Error</b> = |Registrado − Físico| ÷ Registrado",
                 "La diferencia en soles entre lo que registra el sistema y lo que realmente hay en almacén, "
                 "como porcentaje de lo registrado.",
                 f"Enero: |{f2(reg)} − {f2(fis)}| = {f2(dif)} → error = {f2(dif)} ÷ {f2(reg)} = <b>{p1(err)}</b>"),
                ("Calcular la confiabilidad",
                 "<b>Confiabilidad</b> = 1 − Error",
                 f"Es el indicador del objetivo. El estándar es de {p1(o['estandar'])}.",
                 f"Enero: 1 − {p1(err)} = {p1(conf)}. Promedio del año (As-Is): <b>{p1(o['as_is'])}</b>"),
                ("Resultado con RFID (To-Be)",
                 "Mismo cálculo, con <b>lectura RFID</b> en lugar de conteo manual",
                 "Las etiquetas y el lector registran las entradas y salidas automáticamente, así que el sistema "
                 "y el almacén coinciden mucho más.",
                 f"Diciembre con RFID: |{f2(rr)} − {f2(ff)}| = {f2(dd)} → error {p1(ee)}. Promedio del año: "
                 f"<b>{p1(o['to_be'])}</b> de confiabilidad (estándar {p1(o['estandar'])}) · "
                 f"inversión estimada: <b>S/ {f0(inv)}</b>"),
            ]
            nota = f"Inversión en RFID: {comp}."

        elif n == 4:
            prog, ret, cump = (numero("OBJ4", c) for c in ("E25", "C25", "I25"))
            costo, impacto = numero("OBJ4", "J8"), numero("OBJ4", "K25")
            pb, n_ene, lcs, lci = (numero("OBJ4", c) for c in ("K30", "C30", "I30", "M30"))
            p_ene = numero("OBJ4", "G30")
            meta, ret_tb, ahorro = numero("OBJ4", "L67"), numero("OBJ4", "F82"), numero("OBJ4", "L82")
            plan = " → ".join(str(celda("OBJ4", f"B{r}")) for r in range(60, 65) if celda("OBJ4", f"B{r}"))
            pasos = [
                ("Medir el cumplimiento de pedidos",
                 "<b>Cumplimiento</b> = ( Programados − Retrasados ) ÷ Programados",
                 "Es el porcentaje de pedidos que se entregan a tiempo.",
                 f"Año completo: ({f0(prog)} − {f0(ret)}) ÷ {f0(prog)} = <b>{p1(cump)}</b>"),
                ("Ponerle precio a los retrasos",
                 "<b>Impacto</b> = Pedidos retrasados × costo por pedido retrasado",
                 "Cada pedido que no se entrega a tiempo tiene un costo estimado para la empresa.",
                 f"{f0(ret)} pedidos × S/ {f0(costo)} = <b>S/ {f0(impacto)}</b> al año"),
                ("Vigilar si el proceso está bajo control",
                 f"<b>LC</b> = {pbar} &nbsp;·&nbsp; <b>LCS / LCI</b> = {pbar} ± 3 √( {pbar} (1 − {pbar}) ÷ n )",
                 "Es el gráfico de control p: muestra si la proporción de pedidos retrasados de cada mes se mantiene "
                 "dentro de lo esperado. El límite inferior no baja de 0 ni el superior pasa de 1.",
                 f"Enero: {pbar} = {f0(ret)} ÷ {f0(prog)} = {p1(pb)} · n = {f0(n_ene)} pedidos → "
                 f"LCS = <b>{p1(lcs)}</b> · LCI = <b>{p1(lci)}</b> (retraso de enero: {p1(p_ene)})"),
                ("Proponer la programación EDD",
                 "<b>Retrasados To-Be</b> = Programados × ( 1 − meta de cumplimiento )",
                 f"EDD (Earliest Due Date): se despacha primero el pedido cuya fecha de entrega vence antes. "
                 f"Plan: {plan}.",
                 f"Meta {p1(meta)}: {f0(prog)} × (1 − {meta:g}) = <b>{f0(ret_tb)}</b> retrasados · ahorro = "
                 f"({f0(ret)} − {f0(ret_tb)}) × S/ {f0(costo)} = <b>S/ {f0(ahorro)}</b>"),
            ]
            nota = ("El 80 % es una meta de mejora propuesta (escenario To-Be), no un resultado ya implementado. "
                    "Los ahorros se estiman con el costo por pedido retrasado indicado en el Excel.")
    except Exception:
        st.caption("No se pudo leer del Excel algún dato de esta sección.")
        return

    st.subheader("¿Cómo se calculó?")
    st.markdown("""
<style>
@keyframes calcIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
.calc { position: relative; margin: .6rem 0 .4rem; }
.calc::before { content: ""; position: absolute; left: 19px; top: 24px; bottom: 40px; width: 2px;
  background: linear-gradient(180deg, rgba(255,200,0,.9), rgba(255,200,0,.12)); }
.calc-paso { position: relative; display: flex; gap: 22px; padding-bottom: 22px;
  animation: calcIn .6s ease-out both; animation-delay: calc(var(--i) * .12s); }
.calc-nodo { flex: 0 0 40px; height: 40px; position: relative; z-index: 1;
  background: linear-gradient(135deg, #FFE98A, #FFC800 50%, #D99A00);
  clip-path: polygon(25% 4%, 75% 4%, 100% 50%, 75% 96%, 25% 96%, 0 50%); }
.calc-nodo i { position: absolute; inset: 2px; display: grid; place-items: center; background: #0E1218;
  color: #FFC800; font-size: .85rem; font-weight: 700; font-style: normal;
  clip-path: polygon(25% 4%, 75% 4%, 100% 50%, 75% 96%, 25% 96%, 0 50%); }
.calc-cuerpo { flex: 1; min-width: 0; position: relative; overflow: hidden; border-radius: 14px;
  background: linear-gradient(160deg, #171C26 0%, #0F131A 100%); border: 1px solid rgba(255,200,0,.18);
  padding: 18px 24px 18px; }
.calc-cuerpo::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
  background: linear-gradient(90deg, transparent, #FFC800, transparent); }
.calc-kick { color: #FFC800; letter-spacing: .26em; text-transform: uppercase; font-size: .7rem; font-weight: 700; }
.calc-formula { font-family: 'Instrument Serif', Georgia, serif; font-size: clamp(1.35rem, 1.9vw, 1.95rem);
  line-height: 1.3; margin: .4rem 0 .55rem; color: #F2EDE3; }
.calc-formula b { color: #FFC800; font-weight: 400; }
.calc-texto { color: #B9BFCB; font-size: .95rem; line-height: 1.55; }
.calc-ejemplo { margin-top: 12px; padding: 10px 14px; border-left: 2px solid #FFC800; border-radius: 0 8px 8px 0;
  background: rgba(255,200,0,.07); font-size: .95rem; line-height: 1.65; font-variant-numeric: tabular-nums; }
.calc-ejemplo small { display: block; color: #9AA3B2; letter-spacing: .22em; text-transform: uppercase;
  font-size: .62rem; margin-bottom: 3px; }
.calc-ejemplo b { color: #FFC800; }
.calc-nota { margin: 2px 0 8px 62px; color: #9AA3B2; font-size: .85rem; line-height: 1.5; }
.calc-nota b { color: #FFC800; }
</style>
""", unsafe_allow_html=True)

    html = ""
    for i, (titulo, formula, explica, ejemplo) in enumerate(pasos, 1):
        html += (
            f'<div class="calc-paso" style="--i:{i}"><div class="calc-nodo"><i>{i}</i></div>'
            f'<div class="calc-cuerpo"><div class="calc-kick">{titulo}</div>'
            f'<div class="calc-formula">{formula}</div><div class="calc-texto">{explica}</div>'
            f'<div class="calc-ejemplo"><small>Con los datos de tu Excel</small>{ejemplo}</div></div></div>'
        )
    st.markdown(f'<div class="calc">{html}</div>', unsafe_allow_html=True)
    if nota:
        st.markdown(f'<div class="calc-nota"><b>Nota ·</b> {nota}</div>', unsafe_allow_html=True)
# ---------- Franja con video y título (se usa en todos los capítulos) ----------
CSS_BANNER = """
<style>
[data-testid="stMainBlockContainer"] { padding: 0 6rem 3rem 6rem !important; }
.banner-video {
  position: relative; overflow: hidden; margin: 0 -6rem 1.8rem -6rem;
  height: clamp(220px, 30vh, 320px);
  border-radius: 0 0 24px 24px; background: #0E1117;
  border-bottom: 1px solid rgba(255,200,0,.5);
  box-shadow: 0 20px 50px rgba(0,0,0,.55), 0 2px 24px rgba(255,200,0,.12);
}
.banner-video video {
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; object-position: center 40%;
  animation: bannerZoom 9s ease-out both;
}
@keyframes bannerZoom { from { transform: scale(1.1); } to { transform: scale(1); } }
.banner-velo {
  position: absolute; inset: 0;
  background:
    linear-gradient(90deg, rgba(8,10,15,.88) 0%, rgba(8,10,15,.45) 50%, rgba(8,10,15,.08) 100%),
    linear-gradient(0deg, rgba(8,10,15,.75) 0%, transparent 60%);
}
.banner-titulo {
  position: absolute; left: 6rem; bottom: 1.8rem; z-index: 2; max-width: calc(100% - 9rem);
  font-family: 'Instrument Serif', 'Cormorant Garamond', Georgia, serif;
  font-weight: 400; font-size: clamp(2.2rem, 3.4vw, 4.2rem); line-height: 1.05;
  color: #fff; text-shadow: 0 2px 24px rgba(0,0,0,.6);
  animation: tituloEntra 1.4s ease-out .3s both;
}
.banner-titulo::after {
  content: ""; display: block; width: 90px; height: 3px; margin-top: 12px;
  background: linear-gradient(90deg, #FFC800, transparent);
}
@keyframes tituloEntra { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
</style>
"""


def banner(titulo):
    st.markdown(
        CSS_BANNER
        + '<div class="banner-video">'
        '<video autoplay muted loop playsinline preload="auto">'
        '<source src="app/static/operarios.mp4" type="video/mp4"></video>'
        '<div class="banner-velo"></div>'
        f'<div class="banner-titulo">{titulo}</div></div>',
        unsafe_allow_html=True,
    )
import nuevas_secciones as ns

CTX = dict(banner=banner, ficha=ficha, celda=celda, numero=numero, tabla=tabla,
           texto=texto, OBJETIVOS=OBJETIVOS, ARCHIVO_EXCEL=ARCHIVO_EXCEL)
# ---------- Contenido según la opción elegida ----------
if seccion == "Carátula":
        # ----- Edita estos datos con los de tu equipo -----
    INSTITUCION = "Universidad Privada del Norte"
    FACULTAD = "Facultad de Ingeniería Industrial"
    CURSO = "Gestión Estratégica de Operaciones"
    TITULO_1 = "Dashboard:"
    TITULO_2 = "Baja rotación de inventarios"
    INTEGRANTES = [
        "DIANA MARIBEL GARCIA SALAZAR",
        "YASSER ARAFAT LUQUE GARCIA",
        "ERIG JOHAN DIAZ PERALTA",
        "JOSUE EDUARDO RAVELLO YASAKA",
    ]
    DOCENTE = "ALDO GUILLERMO RIVADENEYRA CUYA"
    FECHA = "30 noviembre del 2026"
    # --------------------------------------------------

    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,wght@0,400;0,600;0,700;0,800;1,400&display=swap');

[data-testid="stMainBlockContainer"] { padding-top: 0.3rem !important; padding-bottom: 0.3rem !important; }
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] { gap: 0 !important; }
.caratula {
  position: relative; overflow: hidden;
  height: calc(100vh - 1.2rem); min-height: 520px;
  border-radius: 16px; border: 1px solid rgba(255,255,255,.08);
  background: radial-gradient(ellipse at center, #1b2130 0%, #0E1117 75%);
  display: flex; flex-direction: column; align-items: center;
  justify-content: space-between; text-align: center;
  padding: 4vh 9%; box-sizing: border-box; color: #fff;
  font-family: 'Source Serif 4', Georgia, serif;
}
.caratula > div:not(.hoja):not(.arcos):not(.puntos) { position: relative; z-index: 2; }
/* --- Textos --- */
.univ  { font-size: min(3.4vh, 2.2vw); font-weight: 800; color: #FFC800; letter-spacing: .06em; text-transform: uppercase; }
.fac   { font-size: min(2.6vh, 1.7vw); font-weight: 600; margin-top: .6vh; }
.curso { font-size: min(2.3vh, 1.5vw); font-style: italic; color: #C9CED6; margin-top: .4vh; }
.linea { width: min(55%, 520px); height: 2px; margin: 2vh auto; background: rgba(255,200,0,.65); }
.t1 { font-size: min(8.5vh, 5.2vw); font-weight: 800; color: #FFC800; text-transform: uppercase; line-height: 1.05; }
.t2 { font-size: min(5.6vh, 3.6vw); font-weight: 400; color: #E6E8EB; text-transform: uppercase; line-height: 1.1; }
.rotulo { font-size: min(2.2vh, 1.4vw); font-weight: 700; color: #FFC800; letter-spacing: .18em; text-transform: uppercase; margin-bottom: 1vh; }
.nombres { display: grid; grid-template-columns: 1fr 1fr; gap: .8vh 4vw; }
.nombre { font-size: min(2.2vh, 1.4vw); font-weight: 600; }
.docente { font-size: min(2.4vh, 1.5vw); font-weight: 600; }
.fecha { font-size: min(2.1vh, 1.4vw); font-style: italic; color: #C9CED6; margin-top: .5vh; }

/* --- Hojas amarillas (esquinas: arriba-izquierda y abajo-derecha) --- */
.hoja { position: absolute; width: 70px; z-index: 1; }
.hoja i { display: block; width: 70px; height: 70px; background: #FFC800; }
.hoja i:first-child { border-radius: 0 100% 0 100%; }
.hoja i:last-child  { border-radius: 100% 0 100% 0; }
.h-izq { left: -26px; top: 14%; }
.h-der { right: -26px; bottom: 14%; transform: rotate(180deg); }

/* --- Rayitas blancas (esquinas: arriba-derecha y abajo-izquierda) --- */
.arcos { position: absolute; width: 0; height: 0; z-index: 1; }
.arcos span { position: absolute; border: 2px solid rgba(255,255,255,.8); border-radius: 50%; }
.a-der { right: 0; top: 0; }
.a-der span { right: 0; top: 0; transform: translate(50%, -50%); }
.a-izq { left: 0; bottom: 0; }
.a-izq span { left: 0; bottom: 0; transform: translate(-50%, 50%); }
.arcos span:nth-child(1) { width: 90px;  height: 90px; }
.arcos span:nth-child(2) { width: 140px; height: 140px; }
.arcos span:nth-child(3) { width: 190px; height: 190px; }
.arcos span:nth-child(4) { width: 240px; height: 240px; }

/* --- Puntos amarillos --- */
.puntos { position: absolute; width: 110px; height: 70px; z-index: 1;
  background-image: radial-gradient(#FFC800 2px, transparent 2.5px); background-size: 16px 16px; }
.p-der { top: 5%; right: 12%; }
.p-izq { bottom: 5%; left: 12%; }
</style>
""", unsafe_allow_html=True)

    nombres_html = "".join(f'<div class="nombre">{n}</div>' for n in INTEGRANTES)
    st.markdown(
        '<div class="caratula">'
        '<div class="hoja h-izq"><i></i><i></i></div>'
        '<div class="hoja h-der"><i></i><i></i></div>'
        '<div class="arcos a-der"><span></span><span></span><span></span><span></span></div>'
        '<div class="arcos a-izq"><span></span><span></span><span></span><span></span></div>'
        '<div class="puntos p-der"></div><div class="puntos p-izq"></div>'
        f'<div><div class="univ">{INSTITUCION}</div>'
        f'<div class="fac">{FACULTAD}</div>'
        f'<div class="curso">{CURSO}</div></div>'
        f'<div><div class="linea"></div><div class="t1">{TITULO_1}</div>'
        f'<div class="t2">{TITULO_2}</div><div class="linea"></div>'
        f'<div class="rotulo">Integrantes</div><div class="nombres">{nombres_html}</div></div>'
        f'<div><div class="rotulo">Docente</div><div class="docente">{DOCENTE}</div>'
        f'<div class="fecha">{FECHA}</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )

elif seccion == "Planteamiento":
    banner("Planteamiento del problema")
    problema = str(celda(P, "F8", "BAJA ROTACIÓN DE INVENTARIOS")).capitalize().replace("rotacion", "rotación")
    st.markdown(
        '<div style="margin:.2rem 0 .6rem">'
        '<div style="color:#FFC800;letter-spacing:.3em;text-transform:uppercase;font-size:.72rem;font-weight:700">Problema general</div>'
        f'<div style="font-size:1.5rem;font-weight:600;line-height:1.25;color:#F2EDE3;margin-top:.15rem">{problema}</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.caption(celda(P, "F3", ""))
    st.info(f"**Objetivo general:** {celda(P, 'R4', '')}")

    rot_actual = numero(P, "H7")
    rot_ref = numero(P, "H13")
    imp_econ = numero(P, "H15")
    ingresos = numero("Flujo Caja", "J15")
    pct_ingresos = (imp_econ / ingresos * 100) if imp_econ and ingresos else None

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rotación actual", f"{rot_actual:.2f} veces/año" if rot_actual else "—")
    k2.metric("Rotación de referencia", f"{rot_ref:.0f} veces/año" if rot_ref else "—")
    k3.metric("Impacto económico", f"S/ {imp_econ:,.0f}" if imp_econ else "—")
    k4.metric("Impacto vs. ingresos anuales",
              f"{pct_ingresos:.1f}%" if pct_ingresos is not None else "—",
              help="Impacto económico ÷ ingresos anuales (hoja Flujo Caja, celda J15).")
    if ingresos:
        st.caption(f"Ingresos anuales: S/ {ingresos:,.0f} (hoja Flujo Caja). "
                   f"El impacto del problema equivale al {pct_ingresos:.1f}% de lo que factura la empresa en un año.")

    st.subheader("Del problema a la solución")
    st.caption("Haz clic en cada objetivo del anillo para ver su detalle.")

    def limpia(v):
        v = "—" if v is None else str(v)
        return v.capitalize() if v.isupper() else v

    datos = [{
        "n": o["n"], "corto": o["corto"],
        "motivo": limpia(o["motivo"]), "causa": limpia(o["causa"]),
        "herramienta": str(o["herramienta"] or "—"), "indicador": str(o["indicador"] or "—"),
        "as_is": texto(o["as_is"], o["unidad"]), "to_be": texto(o["to_be"], o["unidad"]),
        "estandar": texto(o["estandar"], o["unidad"]), "cumple": bool(o["cumple"]),
    } for o in OBJETIVOS]
    centro = {"actual": f"{rot_actual:.2f}" if rot_actual else "—",
              "ref": f"{rot_ref:.0f}" if rot_ref else "—"}

    with open("rueda.html", encoding="utf-8") as f:
        html_rueda = f.read()
    html_rueda = (html_rueda
                  .replace("__DATOS__", json.dumps(datos, ensure_ascii=False).replace("</", "<\\/"))
                  .replace("__CENTRO__", json.dumps(centro, ensure_ascii=False)))
    bloque_html(html_rueda, 640)

        # ---------- Impacto económico ----------
    st.subheader("Impacto económico: de dónde sale el ahorro")

    imp1_antes, imp1_desp = numero(P, "AA7"), numero(P, "AB7")
    hay_obj1 = imp1_antes is not None and imp1_desp is not None
    imp2_antes, imp2_desp = numero("OBJ2", "H125") or 0, numero("OBJ2", "K125") or 0
    imp3_antes = sum(numero("OBJ3", f"L{r}") or 0 for r in range(40, 52))
    imp3_desp = sum(numero("OBJ3", f"L{r}") or 0 for r in range(211, 223))
    imp4_antes, imp4_desp = numero("OBJ4", "J82") or 0, numero("OBJ4", "K82") or 0
    inversion = numero("OBJ3", "P114") or 0

    etapas = []  # (nombre, costo antes, costo después)
    if hay_obj1:
        etapas.append(("Obj. 1 · Pronóstico", imp1_antes, imp1_desp))
    etapas += [("Obj. 2 · EOQ", imp2_antes, imp2_desp),
               ("Obj. 3 · RFID", imp3_antes, imp3_desp),
               ("Obj. 4 · Despachos EDD", imp4_antes, imp4_desp)]
    ahorros = [a - d for _, a, d in etapas]
    total_antes = sum(a for _, a, _ in etapas)
    total_desp = sum(d for _, _, d in etapas)
    ahorro_total = sum(ahorros)

    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Costo actual del problema", f"S/ {total_antes:,.0f}")
    e2.metric("Costo con la mejora", f"S/ {total_desp:,.0f}")
    e3.metric("Ahorro estimado", f"S/ {ahorro_total:,.0f}",
              f"-{ahorro_total / total_antes * 100:.0f}%" if total_antes else None,
              delta_color="inverse")
    e4.metric("Inversión en RFID", f"S/ {inversion:,.0f}")

    def _signo(a):
        return f"-S/ {a:,.0f}" if a >= 0 else f"+S/ {abs(a):,.0f}"

    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=["absolute"] + ["relative"] * len(etapas) + ["total"],
        x=["Costo actual (As-Is)"] + [e[0] for e in etapas] + ["Costo con la mejora (To-Be)"],
        y=[total_antes] + [-a for a in ahorros] + [0],
        text=[f"S/ {total_antes:,.0f}"] + [_signo(a) for a in ahorros] + [f"S/ {total_desp:,.0f}"],
        textposition="outside",
        connector={"line": {"color": "rgba(255,255,255,.35)", "dash": "dot"}},
        decreasing={"marker": {"color": "#22C55E"}},
        increasing={"marker": {"color": "#E5484D"}},
        totals={"marker": {"color": AMARILLO}},
    ))
    fig.update_layout(height=440, showlegend=False, margin=dict(l=10, r=10, t=30, b=10),
                      yaxis=dict(title="Soles (S/)", range=[0, total_antes * 1.15]))
    st.plotly_chart(fig, width="stretch", key="cascada_ahorro")

    if hay_obj1:
        detalle = ("Obj. 1: diferencia de costo entre el pronóstico actual y el mejorado. "
                   "Obj. 2: valor del exceso de inventario. Obj. 3: diferencia valorizada entre "
                   "inventario físico y de sistema. Obj. 4: costo de pedidos retrasados.")
        objs = "1, 2, 3 y 4"
    else:
        detalle = ("Obj. 2: valor del exceso de inventario. Obj. 3: diferencia valorizada entre "
                   "inventario físico y de sistema. Obj. 4: costo de pedidos retrasados. "
                   "El Objetivo 1 aún no tiene valor en soles en el Excel (se agrega solo al llenar "
                   "Planteamiento!AA7 y AB7).")
        objs = "2, 3 y 4"
    st.caption(f"Suma de los objetivos con impacto en soles en tu Excel ({objs}). {detalle}")
    if ingresos:
        st.caption(f"El ahorro estimado (S/ {ahorro_total:,.0f}) equivale al "
                   f"{ahorro_total / ingresos * 100:.1f}% de los ingresos anuales (S/ {ingresos:,.0f}).")
elif seccion == "Dashboard general":
    banner("Dashboard general")
    st.caption("Resumen de los 4 objetivos para incrementar la rotación de inventarios.")

    k1, k2, k3, k4 = st.columns(4)
    cumplen = sum(o["cumple"] for o in OBJETIVOS)
    k1.metric("Rotación actual", f"{numero(P, 'H7'):.2f}")
    k2.metric("Rotación de referencia", f"{numero(P, 'H13'):.0f}")
    k3.metric("Impacto económico", f"S/ {numero(P, 'H15'):,.0f}")
    k4.metric("Objetivos que cumplen el estándar", f"{cumplen} de {len(OBJETIVOS)}")

    st.subheader("As-Is, Estándar y To-Be de cada objetivo")
    for fila in (OBJETIVOS[:2], OBJETIVOS[2:]):
        cols = st.columns(2)
        for col, o in zip(cols, fila):
            with col:
                st.markdown(f"**Objetivo {o['n']} · {o['corto']}** &nbsp; {etiqueta_cumple(o)}",
                            unsafe_allow_html=True)
                st.caption(f"{o['herramienta']} — {o['indicador']}")
                st.plotly_chart(grafico_tres_barras(o, alto=260), width="stretch",
                                key=f"resumen{o['n']}")

    st.subheader("¿Cuánto de la brecha se cerró?")
    st.caption("100% = el To-Be llega al estándar. Más de 100% = lo supera.")
    cierre = pd.DataFrame([{"Objetivo": f"Obj. {o['n']} · {o['corto']}",
                            "Brecha cerrada (%)": round(o["cierre"], 1)} for o in OBJETIVOS])
    fig = px.bar(cierre, x="Brecha cerrada (%)", y="Objetivo", orientation="h",
                 text="Brecha cerrada (%)", color_discrete_sequence=[AMARILLO])
    fig.add_vline(x=100, line_dash="dash", line_color="#FFFFFF")
    fig.update_layout(height=300, yaxis={"categoryorder": "array",
                                          "categoryarray": list(cierre["Objetivo"])[::-1]})
    st.plotly_chart(fig, width="stretch")

    tabla_resumen = pd.DataFrame([{
        "Objetivo": f"Objetivo {o['n']}", "Indicador": o["indicador"],
        "As-Is": texto(o["as_is"], o["unidad"]), "Estándar": texto(o["estandar"], o["unidad"]),
        "To-Be": texto(o["to_be"], o["unidad"]), "¿Cumple?": "Sí" if o["cumple"] else "No",
    } for o in OBJETIVOS])
    st.dataframe(tabla_resumen, width="stretch", hide_index=True)

elif seccion == "Objetivo 1":
    o = OBJETIVOS[0]
    cabecera_objetivo(o)

    st.subheader("Exactitud por producto")
    fa = tabla("OBJ1", 64, 67, {"Producto": "B", "As-Is": "C", "Estándar": "D", "To-Be": "E"})
    fa_largo = fa.melt(id_vars="Producto", var_name="Escenario", value_name="FA")
    fa_largo["FA (%)"] = (fa_largo["FA"].astype(float) * 100).round(1)
    fig = px.bar(fa_largo, x="Producto", y="FA (%)", color="Escenario", barmode="group",
                 text="FA (%)", color_discrete_map=COLOR_ESC)
    st.plotly_chart(fig, width="stretch")

    st.subheader("Error (MAPE) de cada modelo de pronóstico")
    mape = tabla("OBJ1", 38, 40, {"Producto": "B", "PMS (n=3)": "C", "PMP": "D", "SES": "E",
                                  "Regresión lineal": "F", "Estacional (m=2)": "G",
                                  "Modelo elegido": "H"})
    mape_largo = mape.drop(columns="Modelo elegido").melt(id_vars="Producto", var_name="Modelo",
                                                          value_name="MAPE")
    mape_largo["MAPE (%)"] = (mape_largo["MAPE"].astype(float) * 100).round(1)
    fig = px.bar(mape_largo, x="Producto", y="MAPE (%)", color="Modelo", barmode="group",
                 text="MAPE (%)")
    st.plotly_chart(fig, width="stretch")
    st.caption("Modelo elegido (menor MAPE): " +
               ", ".join(f"{r['Producto']} → {r['Modelo elegido']}" for _, r in mape.iterrows()))

    st.subheader("Demanda real vs. pronóstico")
    bloques = {"Pintura": 10, "Cintillo": 30, "Llave": 50}  # fila donde empieza cada producto
    producto = st.selectbox("Producto", list(bloques))
    ini = bloques[producto]
    pron = tabla("OBJ 1 PRONOSTCS", ini, ini + 11,
                 {"Mes": "A", "Demanda real": "C", "PMS (n=3)": "D", "PMP": "E", "SES": "F",
                  "Regresión lineal": "G", "Estacional (m=2)": "H"})
    elegido = mape.set_index("Producto").get("Modelo elegido", pd.Series()).get(producto)
    modelos = st.multiselect("Modelos a comparar",
                             ["PMS (n=3)", "PMP", "SES", "Regresión lineal", "Estacional (m=2)"],
                             default=[m for m in ["PMS (n=3)", elegido] if m] if elegido else ["PMS (n=3)"])
    fig = px.line(pron, x="Mes", y=["Demanda real"] + modelos, markers=True,
                  labels={"value": "Unidades", "variable": "Serie"})
    st.plotly_chart(fig, width="stretch")
    ver_tabla(pron, f"pronostico_{producto.lower()}")
    calculo_objetivo(o["n"])
    pie_objetivo(o)

elif seccion == "Objetivo 2":
    o = OBJETIVOS[1]
    cabecera_objetivo(o)

    st.subheader("Duración del inventario por mes")
    dur = tabla("OBJ2", 72, 83, {"Mes": "F", "Duración actual (días)": "L",
                                 "Duración con EOQ (días)": "P", "Mejora (días)": "R"})
    dur = filtrar_meses(dur, meses_elegidos)
    fig = px.line(dur, x="Mes", y=["Duración actual (días)", "Duración con EOQ (días)"],
                  markers=True, labels={"value": "Días", "variable": "Escenario"},
                  color_discrete_sequence=[COLOR_ESC["As-Is"], COLOR_ESC["To-Be"]])
    linea_estandar(fig, o["estandar"], f"Estándar {o['estandar']:.0f} días")
    st.plotly_chart(fig, width="stretch")
    ver_tabla(dur, "duracion_inventario")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Lote actual vs. lote óptimo (EOQ)")
        lotes = pd.DataFrame({
            "Producto": ["Pintura", "Cintillo", "Llave"],
            "Lote actual": [numero("OBJ2", "G64"), numero("OBJ2", "K64"), numero("OBJ2", "O64")],
            "EOQ óptimo": [numero("OBJ2", "G65"), numero("OBJ2", "K65"), numero("OBJ2", "O65")],
        })
        fig = px.bar(lotes, x="Producto", y=["Lote actual", "EOQ óptimo"], barmode="group",
                     text_auto=True, labels={"value": "Unidades", "variable": ""},
                     color_discrete_sequence=[COLOR_ESC["As-Is"], COLOR_ESC["To-Be"]])
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Clasificación ABC")
        abc = tabla("OBJ2", 46, 48, {"Producto": "F", "Demanda": "I", "Costo (S/)": "L",
                                     "Valor anual (S/)": "O", "Clase": "R"})
        fig = px.pie(abc, names="Producto", values="Valor anual (S/)", hole=0.5)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Impacto económico mensual: antes vs. después del EOQ")
    imp = tabla("OBJ2", 113, 124, {"Mes": "F", "Antes (S/)": "H", "Después (S/)": "K"})
    imp = filtrar_meses(imp, meses_elegidos)
    fig = px.bar(imp, x="Mes", y=["Antes (S/)", "Después (S/)"], barmode="group",
                 labels={"value": "Soles", "variable": ""},
                 color_discrete_sequence=[COLOR_ESC["As-Is"], COLOR_ESC["To-Be"]])
    st.plotly_chart(fig, width="stretch")
        # ---------- NUEVO · Inventario final por mes (Paso 6) ----------
    st.subheader("Inventario final por mes: actual vs. con EOQ")
    inv = tabla("OBJ2", 72, 83, {"Mes": "F", "Inventario actual (S/)": "H",
                                 "Inventario con EOQ (S/)": "N"})
    inv = filtrar_meses(inv, meses_elegidos)
    fig = px.bar(inv, x="Mes", y=["Inventario actual (S/)", "Inventario con EOQ (S/)"],
                 barmode="group", labels={"value": "Soles", "variable": ""},
                 color_discrete_sequence=[COLOR_ESC["As-Is"], COLOR_ESC["To-Be"]])
    st.plotly_chart(fig, width="stretch", key="obj2_inventario_mensual")

    # ---------- NUEVO · Política de reorden y ciclo de inventario (Paso 5) ----------
    st.subheader("Política de reorden (ROP) y ciclo de gestión del inventario")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Lote óptimo EOQ (Pintura)", f"{numero('OBJ2', 'H145'):,.0f} unid.")
    r2.metric("Stock de seguridad", f"{numero('OBJ2', 'H147'):,.0f} unid.")
    r3.metric("Punto de reorden (ROP)", f"{numero('OBJ2', 'H148'):,.0f} unid.")
    r4.metric("Ciclo entre pedidos", f"{numero('OBJ2', 'H150'):,.1f} días")

    rop = tabla("OBJ2", 142, 150, {"Parámetro": "F", "Pintura (A)": "H", "Cintillo (B)": "J",
                                   "Llave (A)": "L", "Fórmula / criterio": "N"})
    st.dataframe(rop, width="stretch", hide_index=True)

    sim = tabla("OBJ2", 154, 199, {"Día": "F", "Inventario en mano": "G",
                                   "Punto de reorden (ROP)": "H", "Stock de seguridad (SS)": "I",
                                   "Días en tránsito": "J", "Evento": "K"})
    sim["Evento"] = sim["Evento"].astype(str)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sim["Día"], y=sim["Inventario en mano"], mode="lines",
                             name="Inventario en mano", line=dict(color=AMARILLO, width=3),
                             hovertext=sim["Evento"],
                             hovertemplate="Día %{x}<br>%{y:.1f} unid.<br>%{hovertext}<extra></extra>"))
    fig.add_trace(go.Scatter(x=sim["Día"], y=sim["Punto de reorden (ROP)"], mode="lines",
                             name="Punto de reorden (ROP)",
                             line=dict(color=COLOR_ESC["As-Is"], width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=sim["Día"], y=sim["Stock de seguridad (SS)"], mode="lines",
                             name="Stock de seguridad (SS)",
                             line=dict(color=COLOR_ESC["Estándar"], width=2, dash="dot")))
    emi = sim[sim["Evento"].str.contains("EMISI", case=False)]
    rec = sim[sim["Evento"].str.contains("RECEP", case=False)]
    fig.add_trace(go.Scatter(x=emi["Día"], y=emi["Inventario en mano"], mode="markers",
                             name="Emisión de pedido",
                             marker=dict(size=13, color="#3B82F6", symbol="diamond")))
    fig.add_trace(go.Scatter(x=rec["Día"], y=rec["Inventario en mano"], mode="markers",
                             name="Recepción de pedido",         
                             marker=dict(size=13, color="#22C55E", symbol="triangle-up")))
    fig.update_layout(height=430, xaxis_title="Tiempo (días)",
                      yaxis_title="Nivel de inventario (unidades)",
                      margin=dict(l=10, r=10, t=30, b=10),
                      legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, width="stretch", key="obj2_ciclo_rop")
    st.caption("El Excel simula el ciclo de la categoría Pintura (Clase A), 45 días.")
    interp = celda("OBJ2", "M184")
    if interp:
        st.info(str(interp).replace("\n", "  \n"))
    ver_tabla(sim, "ciclo_inventario_pintura")
    calculo_objetivo(o["n"])
    pie_objetivo(o)

elif seccion == "Objetivo 3":
    o = OBJETIVOS[2]
    cabecera_objetivo(o)

    asis = tabla("OBJ3", 40, 51, {"Mes": "G", "Diferencia (S/)": "L", "Error": "N", "Confiabilidad": "P"})
    tobe = tabla("OBJ3", 211, 222, {"Mes": "G", "Diferencia (S/)": "L", "Error": "N", "Confiabilidad": "P"})
    asis["Escenario"], tobe["Escenario"] = "As-Is", "To-Be"
    ambos = filtrar_meses(pd.concat([asis, tobe]), meses_elegidos)
    ambos["Confiabilidad (%)"] = (ambos["Confiabilidad"].astype(float) * 100).round(1)
    ambos["Error (%)"] = (ambos["Error"].astype(float) * 100).round(1)

    st.subheader("Confiabilidad del inventario por mes")
    fig = px.line(ambos, x="Mes", y="Confiabilidad (%)", color="Escenario", markers=True,
                  color_discrete_map=COLOR_ESC)
    linea_estandar(fig, o["estandar"] * 100, f"Estándar {o['estandar'] * 100:.0f}%")
    st.plotly_chart(fig, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Diferencia entre físico y sistema (S/)")
        fig = px.bar(ambos, x="Mes", y="Diferencia (S/)", color="Escenario", barmode="group",
                     color_discrete_map=COLOR_ESC)
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Costo de implementación RFID")
        costos = tabla("OBJ3", 109, 113, {"Componente": "F", "Cantidad": "N",
                                          "Costo unitario (S/)": "O", "Costo total (S/)": "P"})
        fig = px.pie(costos, names="Componente", values="Costo total (S/)", hole=0.5)
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Inversión total estimada: S/ {numero('OBJ3', 'P114'):,.0f}")
    ver_tabla(ambos.drop(columns=["Error", "Confiabilidad"]), "exactitud_inventarios")
    st.subheader("Simulación 3D: operario con lector RFID")
    datos_sim = {"as_is": o["as_is"], "estandar": o["estandar"], "to_be": o["to_be"],
                 "inversion": numero("OBJ3", "P114"),
                 "comp": [{"n": r["Componente"], "c": r["Costo total (S/)"]} for _, r in costos.iterrows()]}
    with open("simulacion_rfid_operario.html", encoding="utf-8") as f:
        html_sim = f.read().replace("__DATOS__", json.dumps(datos_sim, ensure_ascii=False))
    bloque_html(html_sim, 640)
    calculo_objetivo(o["n"])
    pie_objetivo(o)

elif seccion == "Objetivo 4":
    o = OBJETIVOS[3]
    cabecera_objetivo(o)

    cum = tabla("OBJ4", 70, 81, {"Mes": "B", "Programados": "C", "Retrasados As-Is": "D",
                                 "Cumplimiento As-Is": "E", "Retrasados To-Be": "F",
                                 "Cumplimiento To-Be": "H", "Impacto As-Is (S/)": "J",
                                 "Impacto To-Be (S/)": "K", "Ahorro (S/)": "L"})
    cum = filtrar_meses(cum, meses_elegidos)
    graf = cum.assign(**{"As-Is": cum["Cumplimiento As-Is"].astype(float) * 100,
                         "To-Be": cum["Cumplimiento To-Be"].astype(float) * 100})

    st.subheader("Cumplimiento de pedidos por mes")
    fig = px.line(graf, x="Mes", y=["As-Is", "To-Be"], markers=True,
                  labels={"value": "Cumplimiento (%)", "variable": "Escenario"},
                  color_discrete_map=COLOR_ESC)
    linea_estandar(fig, o["estandar"] * 100, f"Meta {o['estandar'] * 100:.0f}%")
    st.plotly_chart(fig, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Impacto económico por retrasos")
        fig = px.bar(cum, x="Mes", y=["Impacto As-Is (S/)", "Impacto To-Be (S/)"], barmode="group",
                     labels={"value": "Soles", "variable": ""},
                     color_discrete_sequence=[COLOR_ESC["As-Is"], COLOR_ESC["To-Be"]])
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Ahorro en los meses elegidos: S/ {cum['Ahorro (S/)'].astype(float).sum():,.0f}")
    with c2:
        st.subheader("Gráfico de control de retrasos (p)")
        ctrl = tabla("OBJ4", 30, 41, {"Mes": "B", "Proporción de retraso": "G",
                                      "LCS": "I", "LC": "K", "LCI": "M"})
        ctrl = filtrar_meses(ctrl, meses_elegidos)
        fig = px.line(ctrl, x="Mes", y=["Proporción de retraso", "LCS", "LC", "LCI"], markers=True,
                      labels={"value": "Proporción", "variable": ""},
                      color_discrete_sequence=[AMARILLO, "#E5484D", "#94A3B8", "#E5484D"])
        st.plotly_chart(fig, width="stretch")

    st.subheader("Plan de programación de despachos")
    plan = tabla("OBJ4", 60, 64, {"Actividad": "B", "Descripción": "E",
                                  "Responsable": "I", "Frecuencia": "K"})
    st.dataframe(plan, width="stretch", hide_index=True)
    ver_tabla(cum, "cumplimiento_pedidos")
    st.subheader("Simulación 3D: despacho de pedidos con EDD")
    datos_sim = {"as_is": o["as_is"], "estandar": o["estandar"], "to_be": o["to_be"],
                 "costo": numero("OBJ4", "J8"), "plan": list(plan["Actividad"])}
    with open("simulacion_despacho_edd.html", encoding="utf-8") as f:
        html_sim = f.read().replace("__DATOS__", json.dumps(datos_sim, ensure_ascii=False))
    bloque_html(html_sim, 640)
    st.subheader("Simulación 3D: ruta del conductor con cámara de cabina")
    datos_ruta = {"estandar": o["estandar"], "costo": numero("OBJ4", "J8")}
    with open("simulacion_ruta_conductor.html", encoding="utf-8") as f:
        html_ruta = f.read().replace("__DATOS__", json.dumps(datos_ruta, ensure_ascii=False))
    bloque_html(html_ruta, 680)
    calculo_objetivo(o["n"])
    pie_objetivo(o)
elif seccion == "Semaforización":
    import semaforo_editable
    semaforo_editable.mostrar(CTX)
elif seccion in ns.SECCIONES_NUEVAS:
    ns.mostrar(seccion, CTX)
    if seccion == "Base de datos":
        st.divider()
        st.subheader("Descargar el Excel")
        st.caption("Archivo de trabajo con todos los cálculos del proyecto.")
        st.markdown("""
<style>
.st-key-dl_excel button {
  background: transparent !important; border: 2px solid #FFC800 !important; border-radius: 999px;
  padding: .6rem 2rem; box-shadow: 0 0 10px rgba(255,200,0,.45);
  transition: box-shadow .25s ease, transform .25s ease;
}
.st-key-dl_excel button p { color: #ffffff !important; font-weight: 600; letter-spacing: .08em; }
.st-key-dl_excel button:hover { box-shadow: 0 0 24px rgba(255,200,0,.85); transform: translateY(-2px); }
</style>
""", unsafe_allow_html=True)
        with open(ARCHIVO_EXCEL, "rb") as f:
            st.download_button(
                "⬇ Descargar Elaborado para Dashboard.xlsx",
                data=f.read(),
                file_name="Elaborado para Dashboard.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_excel",
            )
# ---------- Navegación: Anterior / Siguiente ----------
def ir_a(destino):
    st.session_state.seccion_radio = destino
    st.session_state.subir = True


st.markdown("""
<style>
.st-key-nav_ant button, .st-key-nav_sig button, .st-key-nav_inicio button {
  position: relative; overflow: hidden; width: 100%; min-height: 92px;
  display: flex; flex-direction: column; justify-content: center; gap: 4px;
  padding: 16px 34px; border-radius: 18px;
  background: linear-gradient(160deg, #171C26 0%, #0F131A 100%) !important;
  border: 1px solid rgba(255,200,0,.28) !important;
  box-shadow: 0 10px 30px rgba(0,0,0,.35);
  transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
}
.st-key-nav_ant button { align-items: flex-start; text-align: left; }
.st-key-nav_sig button, .st-key-nav_inicio button { align-items: flex-end; text-align: right; }

/* línea dorada superior */
.st-key-nav_ant button::before, .st-key-nav_sig button::before, .st-key-nav_inicio button::before {
  color: #FFC800; font-size: .68rem; font-weight: 700; letter-spacing: .28em;
}
.st-key-nav_ant button::before    { content: "ANTERIOR"; }
.st-key-nav_sig button::before    { content: "SIGUIENTE"; }
.st-key-nav_inicio button::before { content: "VOLVER AL INICIO"; }

/* brillo que cruza al pasar el mouse */
.st-key-nav_ant button::after, .st-key-nav_sig button::after, .st-key-nav_inicio button::after {
  content: ""; position: absolute; top: 0; left: -60%; width: 40%; height: 100%;
  background: linear-gradient(100deg, transparent, rgba(255,200,0,.18), transparent);
  transform: skewX(-20deg); transition: left .7s ease;
}
.st-key-nav_ant button:hover::after, .st-key-nav_sig button:hover::after,
.st-key-nav_inicio button:hover::after { left: 130%; }

.st-key-nav_ant button p, .st-key-nav_sig button p, .st-key-nav_inicio button p {
  font-family: 'Instrument Serif', Georgia, serif; font-size: 1.75rem; line-height: 1.1;
  color: #F2EDE3 !important; margin: 0; transition: transform .3s ease;
}
.st-key-nav_ant button p::before { content: "←  "; color: #FFC800; }
.st-key-nav_sig button p::after, .st-key-nav_inicio button p::after { content: "  →"; color: #FFC800; }

.st-key-nav_ant button:hover, .st-key-nav_sig button:hover, .st-key-nav_inicio button:hover {
  transform: translateY(-4px); border-color: #FFC800 !important;
  box-shadow: 0 16px 40px rgba(0,0,0,.5), 0 0 26px rgba(255,200,0,.28);
}
.st-key-nav_ant button:hover p { transform: translateX(-6px); }
.st-key-nav_sig button:hover p, .st-key-nav_inicio button:hover p { transform: translateX(6px); }
.st-key-nav_ant button:focus, .st-key-nav_sig button:focus, .st-key-nav_inicio button:focus {
  border-color: #FFC800 !important; box-shadow: 0 0 0 2px rgba(255,200,0,.35);
}
.st-key-nav_ant { display: flex !important; justify-content: flex-start !important; }
.st-key-nav_sig, .st-key-nav_inicio { display: flex !important; justify-content: flex-end !important; }
.st-key-nav_ant button, .st-key-nav_sig button, .st-key-nav_inicio button {
  width: auto !important; min-width: 300px;
}
.nav-linea { height: 1px; margin: 2.2rem 0 1.4rem;
  background: linear-gradient(90deg, transparent, rgba(255,200,0,.6), transparent); }
</style>
<div class="nav-linea"></div>
""", unsafe_allow_html=True)

_i = SECCIONES.index(seccion)
_izq, _der = st.columns(2, gap="large")
with _izq:
    if _i > 0:
        st.button(SECCIONES[_i - 1], key="nav_ant", on_click=ir_a, args=(SECCIONES[_i - 1],))
with _der:
    if _i < len(SECCIONES) - 1:
        st.button(SECCIONES[_i + 1], key="nav_sig", on_click=ir_a, args=(SECCIONES[_i + 1],))
    else:
        st.button(SECCIONES[0], key="nav_inicio", on_click=ir_a, args=(SECCIONES[0],))
# Al navegar con los botones, sube al inicio de la página
if st.session_state.pop("subir", False):
    bloque_html(
        "<script>try{const m=window.parent.document.querySelector('[data-testid=\"stMain\"]');"
        "if(m)m.scrollTo({top:0});}catch(e){}</script>", 1)
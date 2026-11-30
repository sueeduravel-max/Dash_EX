"""
Secciones nuevas del dashboard de Ferreindustrias S.A.C.
Todo se lee del Excel (textos, tablas e IMÁGENES). Si cambias algo en el Excel y guardas,
la web se actualiza al recargar.

Se usa desde app.py:
    import nuevas_secciones as ns
    ns.mostrar(seccion, CTX)
"""
import html as _html
from types import SimpleNamespace

import openpyxl
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image
from io import BytesIO
import os

AMARILLO = "#FFC800"
ROJO = "#E5484D"
VERDE = "#22C55E"
GRIS = "#94A3B8"
AZUL = "#3B82F6"

SECCIONES_NUEVAS = [
    "Empresa", "EOP", "EPR", "Base de datos",
    "Semaforización", "Flujo de caja", "Conclusiones y recomendaciones",
]

# Título que aparece dentro de la franja de video de cada página
TITULOS = {
    "Empresa": "La empresa",
    "EOP": "EOP · Estrategia de operaciones",
    "EPR": "EPR · Estrategia de procesos",
    "Base de datos": "Base de datos",
    "Semaforización": "Semaforización",
    "Flujo de caja": "Flujo de caja",
    "Conclusiones y recomendaciones": "Conclusiones y recomendaciones",
}

CSS = """
<style>
.nx-tit { display:flex; align-items:center; gap:18px; margin:2.4rem 0 1rem; }
.nx-num { flex:0 0 46px; height:46px; display:grid; place-items:center;
  background:linear-gradient(135deg,#FFE98A,#FFC800 50%,#D99A00); color:#0E1117;
  font-weight:800; font-size:.9rem;
  clip-path:polygon(25% 4%,75% 4%,100% 50%,75% 96%,25% 96%,0 50%); }
.nx-kick { color:#FFC800; letter-spacing:.28em; text-transform:uppercase; font-size:.68rem; font-weight:700; }
.nx-h { font-family:'Instrument Serif',Georgia,serif; font-size:clamp(1.7rem,2.3vw,2.5rem);
  line-height:1.1; color:#F2EDE3; }
.nx-linea { height:1px; margin:.2rem 0 1.2rem;
  background:linear-gradient(90deg,rgba(255,200,0,.6),transparent); }

.nx-card { position:relative; overflow:hidden; border-radius:14px; height:100%;
  background:linear-gradient(160deg,#171C26 0%,#0F131A 100%);
  border:1px solid rgba(255,200,0,.18); padding:20px 26px; box-sizing:border-box; }
.nx-card::before { content:""; position:absolute; inset:0 0 auto 0; height:2px;
  background:linear-gradient(90deg,transparent,#FFC800,transparent); }
.nx-card .nx-kick { margin-bottom:.45rem; }
.nx-card .nx-txt { color:#D5D9E0; font-size:1rem; line-height:1.65; }
.nx-card .nx-txt b { color:#FFC800; font-weight:600; }
.nx-card .nx-big { font-family:'Instrument Serif',Georgia,serif; font-size:1.7rem; line-height:1.25; color:#F2EDE3; }
.nx-card .nx-sub { color:#9AA3B2; font-size:.85rem; margin-top:.5rem; }

.nx-hero { font-family:'Instrument Serif',Georgia,serif; font-size:clamp(1.25rem,1.7vw,1.7rem);
  line-height:1.5; color:#F2EDE3; }
.nx-hero p { margin:0 0 .9rem; }
.nx-hero b { color:#FFC800; font-weight:400; }

.nx-nota { margin:.8rem 0 0; padding:12px 16px; border-left:3px solid #FFC800;
  border-radius:0 10px 10px 0; background:rgba(255,200,0,.07); color:#D5D9E0; line-height:1.6; }
.nx-nota b { color:#FFC800; }

[data-testid="stImage"] img { border-radius:14px; border:1px solid rgba(255,200,0,.22);
  box-shadow:0 14px 40px rgba(0,0,0,.45); background:#fff; }

/* tabla simple con el estilo del dashboard */
.nx-tabla { width:100%; border-collapse:collapse; font-size:.95rem; }
.nx-tabla th { text-align:left; color:#FFC800; letter-spacing:.16em; text-transform:uppercase;
  font-size:.66rem; padding:8px 12px; border-bottom:1px solid rgba(255,200,0,.35); }
.nx-tabla td { padding:10px 12px; border-bottom:1px solid rgba(255,255,255,.07); color:#D5D9E0; }
.nx-tabla tr:last-child td { border-bottom:none; }
.nx-ok { background:#14532D; color:#86EFAC; padding:2px 10px; border-radius:999px; font-size:.8rem; font-weight:600; white-space:nowrap; }
.nx-no { background:#4C1D1D; color:#FCA5A5; padding:2px 10px; border-radius:999px; font-size:.8rem; font-weight:600; white-space:nowrap; }

/* semáforo */
.sem-card { position:relative; overflow:hidden; border-radius:16px; height:100%;
  background:linear-gradient(160deg,#171C26 0%,#0F131A 100%);
  border:1px solid rgba(255,200,0,.18); padding:22px 26px; box-sizing:border-box; }
.sem-card::before { content:""; position:absolute; inset:0 0 auto 0; height:2px;
  background:linear-gradient(90deg,transparent,#FFC800,transparent); }
.sem-top .sem-n { color:#FFC800; letter-spacing:.28em; text-transform:uppercase; font-size:.68rem; font-weight:700; }
.sem-top .sem-t { font-family:'Instrument Serif',Georgia,serif; font-size:1.8rem; color:#F2EDE3; line-height:1.1; }
.sem-body { display:flex; align-items:center; justify-content:space-between; gap:20px; margin:18px 0 14px; }
.sem-lamps { display:flex; gap:12px; padding:12px 16px; border-radius:999px;
  background:#0B0E14; border:1px solid rgba(255,255,255,.08); }
.lamp { width:38px; height:38px; border-radius:50%; opacity:.14; border:2px solid rgba(255,255,255,.15); }
.lamp.rojo { background:#E5484D; color:#E5484D; }
.lamp.amarillo { background:#FFC800; color:#FFC800; }
.lamp.verde { background:#22C55E; color:#22C55E; }
.lamp.on { opacity:1; box-shadow:0 0 16px currentColor,0 0 38px currentColor; animation:lampa 2.6s ease-in-out infinite; }
@keyframes lampa { 0%,100% { filter:brightness(1); } 50% { filter:brightness(1.35); } }
.sem-val { text-align:right; }
.sem-val b { display:block; font-family:'Instrument Serif',Georgia,serif; font-size:2.6rem; font-weight:400; color:#F2EDE3; line-height:1; }
.sem-val small { color:#9AA3B2; letter-spacing:.18em; text-transform:uppercase; font-size:.62rem; }
.sem-estado { font-weight:700; letter-spacing:.2em; text-transform:uppercase; font-size:.8rem; margin-bottom:10px; }
.sem-tab { width:100%; border-collapse:collapse; font-size:.92rem; }
.sem-tab td { padding:8px 10px; border-top:1px solid rgba(255,255,255,.07); color:#B9BFCB; }
.sem-tab tr.act td { color:#F2EDE3; background:rgba(255,200,0,.07); font-weight:600; }
.sem-dot { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:8px; vertical-align:middle; }

/* veredicto financiero */
.veredicto { display:flex; align-items:center; gap:20px; padding:18px 24px; border-radius:14px; margin:.4rem 0 1rem; }
.veredicto.si { background:rgba(34,197,94,.10); border:1px solid rgba(34,197,94,.45); }
.veredicto.no { background:rgba(229,72,77,.10); border:1px solid rgba(229,72,77,.45); }
.veredicto .vtag { font-weight:800; letter-spacing:.2em; font-size:.85rem; white-space:nowrap; }
.veredicto.si .vtag { color:#86EFAC; } .veredicto.no .vtag { color:#FCA5A5; }
.veredicto .vtxt { color:#E6E8EB; line-height:1.55; }

/* recomendaciones numeradas */
.nx-rec { display:flex; gap:20px; margin-bottom:16px; }
.nx-rec .nx-num { margin-top:4px; }
.nx-rec .nx-card { flex:1; min-width:0; }
.nx-rec .nx-r-t { font-family:'Instrument Serif',Georgia,serif; font-size:1.45rem; color:#F2EDE3; margin-bottom:.35rem; line-height:1.15; }
.nx-cierre { text-align:center; margin:2.4rem auto 0; max-width:900px; }
.nx-cierre .nx-hero { font-size:clamp(1.2rem,1.6vw,1.6rem); }
</style>
"""


# ---------------------------------------------------------------------------------
#  Utilidades
# ---------------------------------------------------------------------------------
def _esc(v):
    """Texto del Excel -> HTML seguro, con saltos de línea y sin '%%' sobrantes."""
    if v is None:
        return "—"
    t = _html.escape(str(v).strip()).replace("%%", "%")
    return t.replace("\n", "<br>")


def _n(v, d=0):
    return "—" if v is None else f"{v:,.{d}f}"


def _s(v):
    return "—" if v is None else f"S/ {v:,.0f}"


def _p(v, d=1):
    return "—" if v is None else f"{v * 100:.{d}f}%"


def _encabezado(num, titulo, kicker=""):
    st.markdown(
        f'<div class="nx-tit"><div class="nx-num">{num:02d}</div>'
        f'<div><div class="nx-kick">{_esc(kicker) if kicker else "&nbsp;"}</div>'
        f'<div class="nx-h">{_esc(titulo)}</div></div></div>',
        unsafe_allow_html=True,
    )


def _card(kicker, cuerpo_html):
    return (f'<div class="nx-card"><div class="nx-kick">{_esc(kicker)}</div>'
            f'<div class="nx-txt">{cuerpo_html}</div></div>')


# ---------------------------------------------------------------------------------
#  Imágenes: se leen DIRECTO del Excel (según la zona de la hoja donde estén pegadas)
# ---------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _imagenes_excel(ruta, version):
    wb = openpyxl.load_workbook(ruta, data_only=True)
    salida = {}
    for ws in wb.worksheets:
        lista = []
        for im in getattr(ws, "_images", []):
            try:
                a = im.anchor._from
                lista.append((a.col, a.row, im._data()))
            except Exception:
                continue
        salida[ws.title.strip()] = lista
    return salida


@st.cache_data(show_spinner=False)
def _optimizar(datos):
    """Reduce imágenes muy grandes para que la página cargue rápido."""
    try:
        img = Image.open(BytesIO(datos))
        formato = (img.format or "PNG").upper()
        if img.width > 1800:
            alto = int(img.height * 1800 / img.width)
            img = img.resize((1800, alto), Image.LANCZOS)
        buf = BytesIO()
        if formato in ("JPEG", "JPG"):
            img.convert("RGB").save(buf, format="JPEG", quality=90)
        else:
            img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()
    except Exception:
        return datos


def _imagenes_de(hoja, cols, filas):
    """Imágenes de una hoja cuyo ancla (esquina superior izquierda) cae en cols=(c0,c1), filas=(f0,f1).
    Los índices empiezan en 0: columna A = 0, fila 1 = 0."""
    todas = _imagenes_excel(_RUTA["archivo"], _RUTA["version"]).get(hoja, [])
    sel = [(f, c, d) for (c, f, d) in todas if cols[0] <= c <= cols[1] and filas[0] <= f <= filas[1]]
    sel.sort(key=lambda t: (t[0], t[1]))
    return [_optimizar(d) for _, _, d in sel]


def _mostrar_imagen(datos):
    try:
        st.image(datos, width="stretch")
    except Exception:
        st.image(datos, use_container_width=True)


def _bloque_imagenes(num, titulo, kicker, hoja, cols, filas):
    _encabezado(num, titulo, kicker)
    imgs = _imagenes_de(hoja, cols, filas)
    if not imgs:
        st.warning(f"No encontré la imagen de «{titulo}» en la hoja {hoja} del Excel.")
        return
    if len(imgs) == 1:
        _mostrar_imagen(imgs[0])
    else:
        for col, im in zip(st.columns(len(imgs), gap="large"), imgs):
            with col:
                _mostrar_imagen(im)


_RUTA = {"archivo": "", "version": 0}


# ---------------------------------------------------------------------------------
#  1) EMPRESA
# ---------------------------------------------------------------------------------
def _valor_tras_dos_puntos(t):
    t = "" if t is None else str(t)
    return t.split(":", 1)[1].strip() if ":" in t else t.strip()


def empresa(C):
    C.banner(TITULOS["Empresa"])
    H = "EMPRESA"

    _encabezado(1, "Datos de la empresa", "Ferreindustrias S.A.C.")
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        C.ficha("RUC", _esc(_valor_tras_dos_puntos(C.celda(H, "F4"))))
    with k2:
        C.ficha("Tipo de contribuyente", _esc(_valor_tras_dos_puntos(C.celda(H, "F7"))))
    with k3:
        # En el Excel esta celda dice "NOMBRE COMERCIAL" pero contiene la dirección (domicilio fiscal)
        C.ficha("Domicilio fiscal", _esc(_valor_tras_dos_puntos(C.celda(H, "F10"))))
    st.write("")
    st.markdown(_card("Descripción de la empresa", _esc(C.celda(H, "J4"))), unsafe_allow_html=True)

    _encabezado(2, "Misión y visión", "Ferreindustrias S.A.C.")
    m1, m2 = st.columns(2, gap="large")
    with m1:
        st.markdown(_card("Misión", _esc(C.celda(H, "F15"))), unsafe_allow_html=True)
    with m2:
        st.markdown(_card("Visión", _esc(C.celda(H, "K15"))), unsafe_allow_html=True)

    _bloque_imagenes(3, "Ficha RUC (SUNAT)", "Datos oficiales", H, (12, 24), (0, 21))
    _bloque_imagenes(4, "Organigrama", "Estructura", H, (4, 10), (22, 40))
    _bloque_imagenes(5, "Productos", "Catálogo", H, (11, 24), (22, 40))
    _bloque_imagenes(6, "Análisis FODA", "Diagnóstico", H, (4, 14), (40, 70))


# ---------------------------------------------------------------------------------
#  2) EOP
# ---------------------------------------------------------------------------------
def eop(C):
    C.banner(TITULOS["EOP"])
    H = "EOP"
    _bloque_imagenes(1, "Decisiones", "Operaciones", H, (4, 12), (0, 21))
    _bloque_imagenes(2, "Ventaja competitiva de la empresa", "Operaciones", H, (13, 24), (0, 21))
    _bloque_imagenes(3, "Gestión de operaciones", "Operaciones", H, (4, 15), (22, 44))
    _bloque_imagenes(4, "Estrategia corporativa y global", "Estrategia", H, (16, 25), (22, 44))
    _bloque_imagenes(5, "Estrategia de operaciones", "Estrategia", H, (4, 15), (45, 70))
    _bloque_imagenes(6, "Tendencias", "Entorno", H, (16, 25), (45, 70))


# ---------------------------------------------------------------------------------
#  3) EPR
# ---------------------------------------------------------------------------------
def epr(C):
    C.banner(TITULOS["EPR"])
    H = "EPR"
    _bloque_imagenes(1, "Mapa de procesos", "Procesos", H, (4, 10), (0, 21))
    _bloque_imagenes(2, "SIPOC", "Proveedores · entradas · proceso · salidas · clientes", H, (11, 24), (0, 21))
    _bloque_imagenes(3, "DOP", "Diagrama de operaciones del proceso", H, (4, 15), (22, 44))
    _bloque_imagenes(4, "DAP", "Diagrama de análisis del proceso", H, (16, 25), (22, 44))
    _bloque_imagenes(5, "Flujograma", "Flujo de operaciones", H, (4, 15), (45, 70))
    _bloque_imagenes(6, "Matriz de contacto con el cliente", "Posición de la empresa", H, (16, 25), (45, 70))
    explic = C.celda(H, "Q70")
    if explic:
        st.markdown(f'<div class="nx-nota"><b>Explicación ·</b> {_esc(explic)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------------
#  4) BASE DE DATOS (datos de entrada que están dentro del Excel)
# ---------------------------------------------------------------------------------
def _descargar(df, nombre):
    st.download_button("Descargar (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{nombre}.csv", mime="text/csv", key=f"bd_dl_{nombre}")


def _pct_col(df, col, nuevo):
    if col in df.columns:
        df[nuevo] = (pd.to_numeric(df[col], errors="coerce") * 100).round(1)
        df.drop(columns=[col], inplace=True)
    return df


def base_datos(C):
    C.banner(TITULOS["Base de datos"])
    st.caption("Datos de entrada que alimentan los cálculos de los cuatro objetivos. "
               "Se leen del Excel: si cambias un dato allí, se actualiza aquí.")

    # ----- tablas -----
    demanda = None
    for prod, ini in (("Pintura", 10), ("Cintillo", 30), ("Llave", 50)):
        d = C.tabla("OBJ 1 PRONOSTCS", ini, ini + 11, {"Mes": "A", prod: "C"})
        demanda = d if demanda is None else demanda.merge(d, on="Mes", how="left")

    inv_ventas = C.tabla("OBJ2", 13, 24, {"Mes": "F", "Inventario final": "G",
                                          "Ventas promedio": "I", "Duración (días)": "K"})
    inv_ventas["Duración (días)"] = pd.to_numeric(inv_ventas["Duración (días)"], errors="coerce").round(1)
    costos = C.tabla("OBJ2", 46, 48, {"Producto": "F", "Demanda anual": "I",
                                      "Costo unitario (S/)": "L", "Valor anual (S/)": "O", "Clase ABC": "R"})
    costos["Producto"] = costos["Producto"].astype(str).str.strip().str.capitalize()

    unidades = C.tabla("OBJ3", 10, 21, {"Mes": "G", "Pintura": "H", "Cintillo": "J", "Llave": "L",
                                        "Valor del sistema (S/)": "N"})
    unidades["Valor del sistema (S/)"] = pd.to_numeric(unidades["Valor del sistema (S/)"], errors="coerce").round(2)
    registro = C.tabla("OBJ3", 40, 51, {"Mes": "G", "Registrado (S/)": "H", "Físico (S/)": "J",
                                        "Diferencia (S/)": "L", "Error": "N", "Confiabilidad": "P"})
    for c in ("Registrado (S/)", "Físico (S/)", "Diferencia (S/)"):
        registro[c] = pd.to_numeric(registro[c], errors="coerce").round(2)
    registro = _pct_col(registro, "Error", "Error (%)")
    registro = _pct_col(registro, "Confiabilidad", "Confiabilidad (%)")

    pedidos = C.tabla("OBJ4", 13, 24, {"Mes": "B", "Pedidos programados": "E", "Pedidos retrasados": "C",
                                       "Pedidos entregados": "G", "Cumplimiento": "I", "Impacto (S/)": "K"})
    pedidos = _pct_col(pedidos, "Cumplimiento", "Cumplimiento (%)")

    # ----- resumen -----
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Productos analizados", f"{len(costos)}")
    m2.metric("Meses de historial", f"{len(demanda)}")
    m3.metric("Demanda anual (unidades)", _n(C.numero("OBJ2", "I49")))
    m4.metric("Pedidos programados al año", _n(C.numero("OBJ4", "E25")))
    st.write("")

    t1, t2, t3, t4, t5 = st.tabs(["Demanda mensual", "Inventario y ventas", "Costos y ABC",
                                  "Registro de inventario", "Pedidos"])
    with t1:
        st.caption("Demanda real por producto (unidades). Hoja OBJ 1 PRONOSTCS · Objetivo 1.")
        st.dataframe(demanda, width="stretch", hide_index=True)
        _descargar(demanda, "demanda_mensual")
    with t2:
        st.caption("Inventario final, ventas promedio y duración del inventario. Hoja OBJ2 · Objetivo 2.")
        st.dataframe(inv_ventas, width="stretch", hide_index=True)
        _descargar(inv_ventas, "inventario_ventas")
    with t3:
        st.caption("Demanda, costo y valor anual por producto, con su clase ABC. Hoja OBJ2 · Objetivo 2.")
        st.dataframe(costos, width="stretch", hide_index=True)
        _descargar(costos, "costos_abc")
    with t4:
        st.caption("Inventario en unidades según el sistema, y comparación registrado vs. físico. "
                   "Hoja OBJ3 · Objetivo 3.")
        st.dataframe(unidades, width="stretch", hide_index=True)
        _descargar(unidades, "inventario_unidades")
        st.dataframe(registro, width="stretch", hide_index=True)
        _descargar(registro, "inventario_registrado_fisico")
    with t5:
        st.caption("Pedidos programados, retrasados y entregados por mes. Hoja OBJ4 · Objetivo 4.")
        st.dataframe(pedidos, width="stretch", hide_index=True)
        _descargar(pedidos, "pedidos")


# ---------------------------------------------------------------------------------
#  5) SEMAFORIZACIÓN
# ---------------------------------------------------------------------------------
# (objetivo, celda del indicador, filas de criterios, columnas: criterio / rango / cálculo)
_SEM = [
    (0, "B5", (10, 12), ("B", "C", "D")),
    (1, "L5", (10, 12), ("L", "M", "N")),
    (2, "B22", (26, 28), ("B", "C", "D")),
    (3, "L22", (26, 28), ("L", "M", "N")),
]
_COL_SEM = {"ROJO": ROJO, "AMARILLO": AMARILLO, "VERDE": VERDE}


def _leer_semaforos(C):
    H = "SEMAFORO"
    res = []
    for idx, ref, (f0, f1), (cc, cr, cf) in _SEM:
        o = C.OBJETIVOS[idx]
        filas = []
        for f in range(f0, f1 + 1):
            nombre = str(C.celda(H, f"{cc}{f}") or "").strip().upper()
            rango = str(C.celda(H, f"{cr}{f}") or "").strip().capitalize()
            activo = (C.numero(H, f"{cf}{f}") or 0) >= 1
            filas.append((nombre, rango, activo))
        estado = next((n for n, _, a in filas if a), None)
        res.append({"o": o, "valor": C.numero(H, ref), "filas": filas, "estado": estado})
    return res


def _html_semaforo(s):
    o = s["o"]
    lamparas = "".join(
        f'<div class="lamp {n.lower()}{" on" if a else ""}"></div>' for n, _, a in s["filas"]
    )
    filas = "".join(
        f'<tr class="{"act" if a else ""}"><td><span class="sem-dot" style="background:{_COL_SEM.get(n, GRIS)}"></span>'
        f'{_esc(n.capitalize())}</td><td>{_esc(r)}</td><td style="text-align:right">{"●" if a else ""}</td></tr>'
        for n, r, a in s["filas"]
    )
    if s["estado"]:
        color = _COL_SEM.get(s["estado"], GRIS)
        estado = f'<div class="sem-estado" style="color:{color}">{_esc(s["estado"])}</div>'
    else:
        estado = ('<div class="sem-estado" style="color:#9AA3B2">Sin clasificar · el valor cae fuera '
                  'de los rangos del Excel</div>')
    return (
        f'<div class="sem-card"><div class="sem-top"><div class="sem-n">Objetivo {o["n"]}</div>'
        f'<div class="sem-t">{_esc(o["corto"])}</div></div>'
        f'<div class="sem-body"><div class="sem-lamps">{lamparas}</div>'
        f'<div class="sem-val"><b>{_p(s["valor"])}</b><small>Valor del indicador</small></div></div>'
        f'{estado}<table class="sem-tab">{filas}</table></div>'
    )


def semaforizacion(C):
    C.banner(TITULOS["Semaforización"])
    datos = _leer_semaforos(C)

    verdes = sum(d["estado"] == "VERDE" for d in datos)
    amar = sum(d["estado"] == "AMARILLO" for d in datos)
    rojos = sum(d["estado"] == "ROJO" for d in datos)
    sin = sum(d["estado"] is None for d in datos)
    st.caption("Estado de cada objetivo según los rangos definidos en la hoja SEMAFORO del Excel.")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("En verde", f"{verdes} de {len(datos)}")
    k2.metric("En amarillo", f"{amar} de {len(datos)}")
    k3.metric("En rojo", f"{rojos} de {len(datos)}")
    k4.metric("Sin clasificar", f"{sin} de {len(datos)}")
    st.write("")

    for fila in (datos[:2], datos[2:]):
        cols = st.columns(2, gap="large")
        for col, d in zip(cols, fila):
            with col:
                st.markdown(_html_semaforo(d), unsafe_allow_html=True)
        st.write("")


# ---------------------------------------------------------------------------------
#  6) FLUJO DE CAJA
# ---------------------------------------------------------------------------------
def _van_con_captura(C, captura, ahorro2, potencial, tasa_imp, wacc, inversion):
    van = -inversion
    for i, col in enumerate("PQRST", start=1):
        gasto = C.numero("Flujo Caja", f"{col}8") or 0
        dep = C.numero("Flujo Caja", f"{col}9") or 0
        utilidad = ahorro2 + potencial * captura - gasto - dep
        impuesto = max(0.0, utilidad * tasa_imp)
        van += (utilidad - impuesto + dep) / (1 + wacc) ** i
    return van


def _datos_flujo(C):
    H = "Flujo Caja"
    g = lambda r: C.numero(H, r)
    d = {
        "inv": g("J13"), "van": g("H38"), "tir": g("H40"), "bc": g("H42"), "wacc": g("H29"),
        "captura": g("J27"), "potencial": g("J23"), "cok": g("H26"),
        "obj": [(str(C.celda(H, f"F{r}") or "").strip(), g(f"J{r}")) for r in (5, 7, 9, 11)],
        "flujos": [g(c + "35") for c in "FGHIJK"],
        "vp": [g("F35")] + [g(c + "36") for c in "GHIJK"],
        "beneficio": g("P7"),
    }
    # tasa de impuesto: se toma del rótulo "Impuesto a la renta (29.5%)"
    import re
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", str(C.celda(H, "N12") or ""))
    d["tasa_imp"] = float(m.group(1)) / 100 if m else 0.295
    # ahorro del Objetivo 2 que usa el flujo de caja
    a2, d2 = C.numero("OBJ2", "H125"), C.numero("OBJ2", "K125")
    d["ahorro2"] = (a2 - d2) if (a2 is not None and d2 is not None) else None
    # ¿el beneficio anual = ahorro Obj. 2 + captura × ahorro potencial Obj. 4 ?
    d["beneficio_ok"] = (
        d["ahorro2"] is not None and d["potencial"] is not None and d["captura"] is not None
        and d["beneficio"] is not None
        and abs(d["ahorro2"] + d["potencial"] * d["captura"] - d["beneficio"]) < 5
    )
    # periodo de recuperación (años) con el flujo nominal
    acum, rec = 0.0, None
    fl = d["flujos"]
    if all(v is not None for v in fl):
        acum = fl[0]
        for i in range(1, len(fl)):
            if acum + fl[i] >= 0 and fl[i] > 0:
                rec = (i - 1) + (-acum) / fl[i]
                break
            acum += fl[i]
    d["recuperacion"] = rec
    # tasa de captura mínima para que el VAN sea 0 (solo si reproducimos el VAN del Excel)
    d["captura_min"] = None
    try:
        if d["beneficio_ok"] and None not in (d["wacc"], d["inv"], d["van"]):
            args = (d["ahorro2"], d["potencial"], d["tasa_imp"], d["wacc"], d["inv"])
            if abs(_van_con_captura(C, d["captura"], *args) - d["van"]) < 5:
                lo, hi = 0.0, 1.0
                for _ in range(60):
                    mid = (lo + hi) / 2
                    if _van_con_captura(C, mid, *args) >= 0:
                        hi = mid
                    else:
                        lo = mid
                d["captura_min"] = hi
    except Exception:
        pass
    return d


_HERRAMIENTA = {1: "pronóstico", 2: "EOQ", 3: "RFID", 4: "despachos"}


def _etiqueta_inversion(nombre):
    """'IMPLEMENTACION OBJ2' -> 'Objetivo 2 · EOQ' (añade '(estimado)' si el Excel lo indica)."""
    import re
    m = re.search(r"OBJ\s*(\d)", str(nombre).upper())
    base = nombre.strip().capitalize()
    if m:
        n = int(m.group(1))
        base = f"Objetivo {n} · {_HERRAMIENTA.get(n, '')}".rstrip(" ·")
    return base + (" (estimado)" if "estimado" in str(nombre).lower() else "")


def flujo_caja(C):
    C.banner(TITULOS["Flujo de caja"])
    H = "Flujo Caja"
    d = _datos_flujo(C)
    van, tir, wacc, bc, inv = d["van"], d["tir"], d["wacc"], d["bc"], d["inv"]

    if None in (van, tir, wacc, inv):
        st.warning("Faltan datos en la hoja «Flujo Caja» del Excel (VAN, TIR, WACC o inversión).")
        return

    # ----- indicadores -----
    k = st.columns(5)
    k[0].metric("Inversión total", _s(inv))
    k[1].metric("VAN", _s(van))
    k[2].metric("TIR", _p(tir))
    k[3].metric("Beneficio / costo", f"{bc:.2f}" if bc is not None else "—")
    k[4].metric("WACC", _p(wacc))
    st.write("")

    viable = van > 0 and tir > wacc
    if viable:
        txt = (f"El VAN es positivo (<b>{_s(van)}</b>) y la TIR (<b>{_p(tir)}</b>) supera el costo de capital "
               f"(WACC <b>{_p(wacc)}</b>).")
        if d["recuperacion"] is not None:
            txt += f" La inversión se recupera en unos <b>{d['recuperacion']:.1f} años</b> (calculado con el flujo del Excel)."
        if inv and van / inv < 0.10:
            txt += (f" El margen es estrecho: el VAN equivale al {_p(van / inv)} de la inversión y el beneficio/costo "
                    f"es {bc:.2f}.")
        tag, clase = "PROYECTO VIABLE", "si"
    else:
        txt = (f"El VAN es <b>{_s(van)}</b> y la TIR <b>{_p(tir)}</b> frente a un WACC de <b>{_p(wacc)}</b>: "
               f"con estos supuestos el proyecto no cubre su costo de capital.")
        tag, clase = "NO VIABLE CON ESTOS SUPUESTOS", "no"
    st.markdown(f'<div class="veredicto {clase}"><div class="vtag">{tag}</div><div class="vtxt">{txt}</div></div>',
                unsafe_allow_html=True)

    # ----- gráficos del flujo -----
    anos = ["Año 0"] + [f"Año {i}" for i in range(1, 6)]
    flujos, vp = d["flujos"], d["vp"]
    g1, g2 = st.columns(2, gap="large")
    with g1:
        st.subheader("Flujo de caja y valor presente")
        fig = go.Figure()
        fig.add_bar(x=anos, y=flujos, name="Flujo de caja", marker_color=AMARILLO)
        fig.add_bar(x=anos, y=vp, name="Valor presente", marker_color=AZUL)
        fig.update_layout(barmode="group", height=340, margin=dict(l=10, r=10, t=30, b=10),
                          yaxis=dict(title="Soles (S/)"), legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, width="stretch", key="fc_barras")
    with g2:
        st.subheader("Recuperación de la inversión")
        acum, tot = [], 0.0
        for v in flujos:
            tot += v or 0
            acum.append(tot)
        fig = go.Figure(go.Scatter(x=anos, y=acum, mode="lines+markers+text", line=dict(color=AMARILLO, width=3),
                                   text=[f"{v:,.0f}" for v in acum], textposition="top center",
                                   name="Flujo acumulado"))
        fig.add_hline(y=0, line_dash="dash", line_color=GRIS)
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=30, b=10), showlegend=False,
                          yaxis=dict(title="Soles (S/)"))
        st.plotly_chart(fig, width="stretch", key="fc_acum")

    # ----- inversión -----
    st.subheader("Inversión por objetivo")
    i1, i2 = st.columns([1, 1], gap="large")
    etiquetas, valores = [], []
    for nombre, valor in d["obj"]:
        if valor is None:
            continue
        etiquetas.append(_etiqueta_inversion(nombre))
        valores.append(valor)
    with i1:
        fig = go.Figure(go.Pie(labels=etiquetas, values=valores, hole=0.55, textinfo="percent+label",
                               marker=dict(colors=[GRIS, AMARILLO, VERDE, AZUL])))
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), showlegend=False)
        st.plotly_chart(fig, width="stretch", key="fc_inv")
    with i2:
        tabla_inv = pd.DataFrame({"Objetivo": etiquetas, "Inversión (S/)": [f"{v:,.0f}" for v in valores],
                                  "Participación": [_p(v / inv) for v in valores]})
        tabla_inv.loc[len(tabla_inv)] = ["Total", f"{inv:,.0f}", "100.0%"]
        st.dataframe(tabla_inv, width="stretch", hide_index=True)

    # ----- flujo proyectado -----
    st.subheader("Flujo de caja proyectado (5 años)")
    filas = []
    for r in range(7, 14):
        etiqueta = str(C.celda(H, f"N{r}") or "").strip()
        if not etiqueta:
            continue
        vals = [C.numero(H, f"{c}{r}") for c in "PQRST"]
        filas.append([etiqueta] + [f"{v:,.0f}" if v is not None else "—" for v in vals])
    st.dataframe(pd.DataFrame(filas, columns=["Concepto"] + [f"Año {i}" for i in range(1, 6)]),
                 width="stretch", hide_index=True)
    if d["beneficio_ok"]:
        part = d["potencial"] * d["captura"]
        st.markdown(
            f'<div class="nx-nota"><b>Cómo se forma el beneficio anual ·</b> {_s(d["ahorro2"])} (ahorro del Objetivo 2) '
            f'+ {_s(part)} ({_p(d["captura"], 0)} del ahorro potencial del Objetivo 4, de {_s(d["potencial"])}) '
            f'= <b>{_s(d["beneficio"])}</b> al año.</div>', unsafe_allow_html=True)

    # ----- supuestos -----
    st.subheader("Supuestos del modelo")
    g = lambda r: C.numero(H, r)
    sup = [
        ("Ingresos anuales", _s(g("J15"))),
        ("Gasto de mantenimiento anual", _s(g("J17"))),
        ("Depreciación anual (5 años)", _s(g("J19"))),
        ("Financiado con terceros", f"{_s(g('J21'))} (50%)" if g("J21") else "—"),
        ("Ahorro potencial anual (Obj. 4)", _s(g("J23"))),
        ("Tasa de captura", _p(g("J27"), 0)),
        ("Tasa de corte (COK)", _p(g("H26"), 0)),
        ("TEA de la deuda", _p(g("U24"), 2)),
    ]
    for fila in (sup[:4], sup[4:]):
        for col, (t, v) in zip(st.columns(4, gap="medium"), fila):
            with col:
                C.ficha(t, v)
        st.write("")

    # ----- WACC -----
    st.subheader("Costo de capital (WACC)")
    w1, w2 = st.columns([3, 2], gap="large")
    with w1:
        filas = []
        for r, nombre in ((26, "Deuda (pasivos)"), (27, "Patrimonio")):
            filas.append([nombre, _s(g(f"O{r}")), _p(g(f"P{r}"), 0), _p(g(f"Q{r}"), 2), _p(g(f"R{r}"), 2)])
        filas.append(["Total", _s(g("O28")), _p(g("P28"), 0), "—", _p(g("R28"), 2)])
        st.dataframe(pd.DataFrame(filas, columns=["Fuente", "Monto", "Participación", "Costo", "Costo ponderado"]),
                     width="stretch", hide_index=True)
    with w2:
        imgs = _imagenes_de(H, (10, 20), (10, 24))
        if imgs:
            _mostrar_imagen(imgs[0])


# ---------------------------------------------------------------------------------
#  7) CONCLUSIONES Y RECOMENDACIONES (se redactan con los números del Excel)
# ---------------------------------------------------------------------------------
def _totales_ahorro(C):
    n = C.numero
    i2a, i2d = n("OBJ2", "H125") or 0, n("OBJ2", "K125") or 0
    i3a = sum(n("OBJ3", f"L{r}") or 0 for r in range(40, 52))
    i3d = sum(n("OBJ3", f"L{r}") or 0 for r in range(211, 223))
    i4a, i4d = n("OBJ4", "J82") or 0, n("OBJ4", "K82") or 0
    return {"ahorros": [i2a - i2d, i3a - i3d, i4a - i4d],
            "antes": i2a + i3a + i4a, "despues": i2d + i3d + i4d}


def _brecha_txt(o):
    """Cuánto falta (o sobra) respecto al estándar, en texto."""
    if o["unidad"] == "%":
        d = abs(o["estandar"] - o["to_be"]) * 100
        return f"{d:.1f} puntos porcentuales"
    return f"{abs(o['to_be'] - o['estandar']):.1f} días"


def _tabla_resumen(C):
    filas = ""
    for o in C.OBJETIVOS:
        est = ('<span class="nx-ok">Cumple</span>' if o["cumple"] else '<span class="nx-no">Aún no llega</span>')
        filas += (f'<tr><td>Objetivo {o["n"]}</td><td>{_esc(o["corto"])}</td><td>{_esc(C.texto(o["as_is"], o["unidad"]))}</td>'
                  f'<td>{_esc(C.texto(o["estandar"], o["unidad"]))}</td><td><b style="color:#FFC800">'
                  f'{_esc(C.texto(o["to_be"], o["unidad"]))}</b></td><td>{est}</td></tr>')
    return ('<table class="nx-tabla"><tr><th>Objetivo</th><th>Indicador</th><th>As-Is</th><th>Estándar</th>'
            f'<th>To-Be</th><th>Estado</th></tr>{filas}</table>')


def conclusiones(C):
    C.banner(TITULOS["Conclusiones y recomendaciones"])
    O = C.OBJETIVOS
    P = "Planteamiento"
    rot_a, rot_r = C.numero(P, "H7"), C.numero(P, "H13")
    ah = _totales_ahorro(C)
    ahorro_total = sum(ah["ahorros"])
    fc = _datos_flujo(C)
    cumplen = [o for o in O if o["cumple"]]
    no_cumplen = [o for o in O if not o["cumple"]]

    # ---------------- 1. Conclusión general ----------------
    _encabezado(1, "Conclusión general", "Resultado del proyecto")
    p1 = ("La baja rotación de inventarios de Ferreindustrias S.A.C. "
          + (f"(<b>{rot_a:.2f} veces al año</b> frente a una referencia de <b>{rot_r:.0f}</b>) " if rot_a and rot_r else "")
          + "se abordó con cuatro herramientas: el <b>MAPE</b> para pronosticar la demanda, el modelo <b>EOQ</b> para "
            "dimensionar el lote de compra, la tecnología <b>RFID</b> para la exactitud del inventario y la "
            "programación de despachos con regla <b>EDD</b> para el cumplimiento de pedidos.")
    nombres_ok = " y ".join(f"Objetivo {o['n']}" for o in cumplen)
    if cumplen and no_cumplen:
        faltan = "; ".join(f"el Objetivo {o['n']} queda a {_brecha_txt(o)} del estándar" for o in no_cumplen)
        p2 = (f"Con la mejora, <b>{len(cumplen)} de {len(O)} objetivos alcanzan el estándar</b> ({nombres_ok}); "
              f"los demás mejoran frente a la situación actual pero aún no lo alcanzan: {faltan}.")
    elif cumplen:
        p2 = f"Con la mejora, <b>los {len(O)} objetivos alcanzan el estándar</b>."
    else:
        p2 = ("Con la mejora, ningún objetivo alcanza todavía el estándar, aunque todos mejoran frente a la "
              "situación actual.")
    p3 = ""
    if ah["antes"]:
        p3 = (f"En términos económicos, el problema cuesta <b>{_s(ah['antes'])}</b> al año y bajaría a "
              f"<b>{_s(ah['despues'])}</b>: un ahorro estimado de <b>{_s(ahorro_total)}</b> "
              f"({_p(ahorro_total / ah['antes'], 0)}).")
    p4 = ""
    if None not in (fc["van"], fc["tir"], fc["wacc"], fc["inv"]):
        if fc["van"] > 0 and fc["tir"] > fc["wacc"]:
            p4 = (f"Con una inversión de <b>{_s(fc['inv'])}</b>, el proyecto es financieramente viable: VAN de "
                  f"<b>{_s(fc['van'])}</b> y TIR de <b>{_p(fc['tir'])}</b>, superior al WACC de {_p(fc['wacc'])}.")
        else:
            p4 = (f"Con una inversión de <b>{_s(fc['inv'])}</b>, el proyecto no resulta viable con los supuestos "
                  f"actuales: VAN de <b>{_s(fc['van'])}</b> y TIR de {_p(fc['tir'])} frente a un WACC de {_p(fc['wacc'])}.")
    st.markdown(f'<div class="nx-card"><div class="nx-hero"><p>{p1}</p><p>{p2}</p>'
                + (f"<p>{p3}</p>" if p3 else "") + (f"<p>{p4}</p>" if p4 else "") + "</div></div>",
                unsafe_allow_html=True)
    st.write("")
    st.markdown(f'<div class="nx-card">{_tabla_resumen(C)}</div>', unsafe_allow_html=True)

    # ---------------- 2. Conclusiones por objetivo ----------------
    _encabezado(2, "Conclusiones por objetivo", "Qué se logró")
    for fila in (O[:2], O[2:]):
        for col, o in zip(st.columns(2, gap="large"), fila):
            with col:
                est = ('<span class="nx-ok">Cumple el estándar</span>' if o["cumple"]
                       else '<span class="nx-no">Aún no llega al estándar</span>')
                cuerpo = (f'<div class="nx-big">{_esc(o["corto"])}</div>'
                          f'<div style="margin:.6rem 0 .8rem">{est}</div>'
                          f'<div class="nx-txt"><b>{_esc(C.texto(o["as_is"], o["unidad"]))}</b> (As-Is) → '
                          f'<b>{_esc(C.texto(o["to_be"], o["unidad"]))}</b> (To-Be) · estándar '
                          f'{_esc(C.texto(o["estandar"], o["unidad"]))}</div>'
                          f'<div class="nx-sub">{_esc(o["conclusion"])}</div>')
                st.markdown(f'<div class="nx-card"><div class="nx-kick">Objetivo {o["n"]}</div>{cuerpo}</div>',
                            unsafe_allow_html=True)
        st.write("")

    # ---------------- 3. Conclusión financiera ----------------
    _encabezado(3, "Conclusión financiera", "Flujo de caja a 5 años")
    if None not in (fc["van"], fc["tir"], fc["wacc"], fc["inv"]):
        partes_inv = [(n, v) for n, v in fc["obj"] if v is not None]
        mayor = max(partes_inv, key=lambda t: t[1]) if partes_inv else None
        t = (f"La inversión total es de <b>{_s(fc['inv'])}</b>"
             + (f", de la cual el {_p(mayor[1] / fc['inv'], 0)} corresponde al "
                f"{_esc(_etiqueta_inversion(mayor[0]).replace(' (estimado)', ''))}" if mayor else "")
             + f". Descontado al WACC de {_p(fc['wacc'])}, el flujo da un VAN de <b>{_s(fc['van'])}</b>, una TIR de "
               f"<b>{_p(fc['tir'])}</b>"
             + (f" y un beneficio/costo de <b>{fc['bc']:.2f}</b>" if fc["bc"] is not None else "")
             + (f"; la inversión se recupera en unos <b>{fc['recuperacion']:.1f} años</b>" if fc["recuperacion"] is not None else "")
             + ".")
        if fc["beneficio_ok"]:
            t += (f" El flujo es conservador en un aspecto: según su fórmula, el beneficio anual solo reconoce el ahorro del "
                  f"Objetivo 2 ({_s(fc['ahorro2'])}) y el {_p(fc['captura'], 0)} del ahorro potencial del Objetivo 4 "
                  f"({_s(fc['potencial'] * fc['captura'])}); no incluye el ahorro valorizado del Objetivo 3 "
                  f"({_s(ah['ahorros'][1])}).")
        st.markdown(f'<div class="nx-card"><div class="nx-txt">{t}</div></div>', unsafe_allow_html=True)

    # ---------------- 4. Recomendaciones del equipo (Excel) ----------------
    _encabezado(4, "Recomendaciones por objetivo", "Qué hacer en cada frente")
    for fila in (O[:2], O[2:]):
        for col, o in zip(st.columns(2, gap="large"), fila):
            with col:
                tit = "Propuesta" if o["n"] == 4 else "Recomendación"
                st.markdown(f'<div class="nx-card"><div class="nx-kick">Objetivo {o["n"]} · {tit}</div>'
                            f'<div class="nx-big">{_esc(o["corto"])}</div>'
                            f'<div class="nx-sub" style="font-size:.95rem;color:#D5D9E0">{_esc(o["recomendacion"])}</div></div>',
                            unsafe_allow_html=True)
        st.write("")

    # ---------------- 5. Recomendaciones transversales ----------------
    _encabezado(5, "Recomendaciones para el proyecto", "Prioridades de implementación")
    recs = []

    o3 = O[2]
    inv3 = next((v for n, v in fc["obj"] if "OBJ3" in n.upper()), None)
    if inv3 and fc["inv"]:
        if o3["cumple"]:
            recs.append(("Priorizar la implementación de RFID",
                         f"El Objetivo 3 alcanza el estándar de confiabilidad ({_p(o3['to_be'])} frente a "
                         f"{_p(o3['estandar'], 0)}) con solo el {_p(inv3 / fc['inv'], 0)} de la inversión "
                         f"({_s(inv3)} de {_s(fc['inv'])}) y reduce la diferencia valorizada entre inventario físico y de "
                         f"sistema en {_s(ah['ahorros'][1])}. Es el frente con mejor relación resultado/inversión."))
        else:
            recs.append(("Reforzar la implementación de RFID",
                         f"La confiabilidad llega a {_p(o3['to_be'])} y el estándar es {_p(o3['estandar'], 0)}. "
                         f"Con una inversión de {_s(inv3)}, conviene revisar la cobertura de etiquetas y lectores."))

    brechas = []
    for o in no_cumplen:
        if o["n"] in (1, 2):
            brechas.append(f"el Objetivo {o['n']} ({_esc(o['corto']).lower()}) está a {_brecha_txt(o)} del estándar")
    lotes = []
    for nom, lot, eoq in (("F57", "G64", "G65"), ("J57", "K64", "K65"), ("N57", "O64", "O65")):
        a, b, c = C.celda("OBJ2", nom), C.numero("OBJ2", lot), C.numero("OBJ2", eoq)
        if a and b and c and c > b:
            lotes.append(f"{str(a).strip().lower()} (EOQ {c:,.0f} frente a un lote actual de {b:,.0f})")
    if brechas or lotes:
        t = ""
        if brechas:
            t += "Cerrar las brechas pendientes: " + "; ".join(brechas) + ". "
        if lotes:
            t += ("En el modelo EOQ, el lote óptimo es mayor que el actual para " + ", ".join(lotes) +
                  "; antes de aplicarlo conviene validar la capacidad de almacén y el efectivo disponible.")
        recs.append(("Cerrar las brechas de los Objetivos 1 y 2", t.strip()))

    o4 = O[3]
    if fc["beneficio_ok"] and fc["beneficio"]:
        part = fc["potencial"] * fc["captura"]
        t = (f"El {_p(part / fc['beneficio'], 0)} del beneficio anual del flujo de caja ({_s(part)} de {_s(fc['beneficio'])}) "
             f"depende de capturar solo el {_p(fc['captura'], 0)} del ahorro potencial del Objetivo 4 "
             f"({_s(fc['potencial'])}).")
        if fc["captura_min"] is not None:
            t += (f" Con este modelo, el VAN se hace cero si la captura baja a cerca de {_p(fc['captura_min'], 1)}, "
                  f"por lo que conviene validar ese supuesto con un piloto.")
        recs.append(("Validar el supuesto de captura del Objetivo 4", t))
    if o4:
        recs.append(("Ejecutar la programación EDD como piloto",
                     f"El {_p(o4['to_be'], 0)} de cumplimiento es una meta de mejora propuesta, no un resultado ya medido "
                     f"(hoy {_p(o4['as_is'])}). Se recomienda implementar el piloto y seguirlo con el gráfico de control p "
                     f"antes de contar el ahorro de {_s(ah['ahorros'][2])}."))

    sem = _leer_semaforos(C)
    v = sum(s["estado"] == "VERDE" for s in sem)
    a_ = sum(s["estado"] == "AMARILLO" for s in sem)
    r_ = sum(s["estado"] == "ROJO" for s in sem)
    recs.append(("Usar la semaforización como tablero de seguimiento",
                 f"Revisar los cuatro indicadores cada mes. Hoy hay {v} en verde, {a_} en amarillo y {r_} en rojo según "
                 f"los rangos definidos en el Excel; actualizar esos valores con datos reales después de implementar "
                 f"cada herramienta."))

    for i, (tit, cuerpo) in enumerate(recs, 1):
        st.markdown(f'<div class="nx-rec"><div class="nx-num">{i}</div><div class="nx-card">'
                    f'<div class="nx-r-t">{_esc(tit)}</div><div class="nx-txt">{cuerpo}</div></div></div>',
                    unsafe_allow_html=True)

    # ---------------- Cierre ----------------
    if cumplen:
        cierre = (f"En conjunto, la propuesta demuestra que ordenar el pronóstico, el abastecimiento, el control del "
                  f"inventario y los despachos mejora la rotación de Ferreindustrias S.A.C.; su éxito dependerá de "
                  f"sostener el seguimiento mensual y de validar los supuestos que aún son metas.")
    else:
        cierre = ("En conjunto, la propuesta mejora los indicadores de Ferreindustrias S.A.C., pero requiere seguir "
                  "ajustándose para llegar a los estándares definidos.")
    st.markdown(f'<div class="nx-cierre"><div class="nx-linea"></div><div class="nx-hero">{cierre}</div></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------------
#  Punto de entrada
# ---------------------------------------------------------------------------------
def mostrar(seccion, ctx):
    """ctx: diccionario con banner, ficha, celda, numero, tabla, texto, OBJETIVOS y ARCHIVO_EXCEL."""
    C = SimpleNamespace(**ctx)
    _RUTA["archivo"] = C.ARCHIVO_EXCEL
    _RUTA["version"] = os.path.getmtime(C.ARCHIVO_EXCEL)
    st.markdown(CSS, unsafe_allow_html=True)
    {
        "Empresa": empresa,
        "EOP": eop,
        "EPR": epr,
        "Base de datos": base_datos,
        "Semaforización": semaforizacion,
        "Flujo de caja": flujo_caja,
        "Conclusiones y recomendaciones": conclusiones,
    }[seccion](C)

"""Semaforización editable.

Los valores iniciales salen de la hoja SEMAFORO del Excel (B5, L5, B22, L22).
El usuario puede cambiarlos en la web: el número grande, la luz del semáforo,
la fila resaltada y los contadores de arriba se actualizan al instante.
Los cambios NO se guardan en el Excel (solo viven en la sesión del navegador).
"""
import streamlit as st

# ---------------------------------------------------------------------------
# Reglas = las mismas fórmulas IF() de la hoja SEMAFORO (valores en puntos %).
# Si cambias un umbral en el Excel, cámbialo también aquí.
# "rangos" = celdas del Excel con el texto de cada rango (rojo, amarillo, verde).
# ---------------------------------------------------------------------------
CONFIG = [
    dict(n=1, titulo="Pronóstico de la demanda", valor="B5", rangos=("C10", "C11", "C12"),
         rojo=lambda p: p > 15, amarillo=lambda p: 10 <= p <= 15, verde=lambda p: p < 10),
    dict(n=2, titulo="Duración del inventario", valor="L5", rangos=("M10", "M11", "M12"),
         rojo=lambda p: p > 40, amarillo=lambda p: 20 <= p <= 31, verde=lambda p: p < 20),
    dict(n=3, titulo="Exactitud de inventarios", valor="B22", rangos=("C26", "C27", "C28"),
         rojo=lambda p: p < 90, amarillo=lambda p: 91 <= p <= 96, verde=lambda p: p > 96),
    dict(n=4, titulo="Cumplimiento de pedidos", valor="L22", rangos=("M26", "M27", "M28"),
         rojo=lambda p: p < 15, amarillo=lambda p: 15 <= p <= 30, verde=lambda p: p > 30),
]
HOJA = "SEMAFORO"
COLORES = {"rojo": "#E5484D", "amarillo": "#FFD400", "verde": "#22C55E"}
NOMBRES = {"rojo": "Rojo", "amarillo": "Amarillo", "verde": "Verde"}

CSS = """
<style>
.sem-card { position: relative; overflow: hidden; border-radius: 18px; padding: 22px 26px 8px;
  background: linear-gradient(160deg, #171C26 0%, #0F131A 100%); border: 1px solid rgba(255,200,0,.22); }
.sem-card::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
  background: linear-gradient(90deg, transparent, #FFC800, transparent); }
.sem-kick { color: #FFC800; letter-spacing: .3em; text-transform: uppercase; font-size: .7rem; font-weight: 700; }
.sem-titulo { font-family: 'Instrument Serif', Georgia, serif; font-size: 2rem; line-height: 1.1; color: #F2EDE3; margin: 2px 0 14px; }
.sem-fila { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.sem-caja { display: flex; gap: 12px; padding: 12px 16px; border-radius: 999px; background: #0B0E14;
  border: 1px solid rgba(255,255,255,.06); }
.sem-luz { width: 46px; height: 46px; border-radius: 50%; transition: all .35s ease; }
.sem-valor { text-align: right; }
.sem-num { font-family: 'Instrument Serif', Georgia, serif; font-size: 3.4rem; line-height: 1; color: #F2EDE3; }
.sem-lbl { color: #9AA3B2; letter-spacing: .22em; text-transform: uppercase; font-size: .62rem; margin-top: 6px; }
.sem-estado { margin: 16px 0 8px; font-weight: 700; letter-spacing: .3em; text-transform: uppercase; font-size: .8rem; }
.sem-tabla { width: 100%; border-collapse: collapse; margin-bottom: 10px; }
.sem-tabla td { padding: 11px 12px; border: 1px solid rgba(255,255,255,.08); color: #CFCABF; font-size: .95rem; }
.sem-tabla tr.act td { background: rgba(255,200,0,.08); color: #fff; font-weight: 700; }
.sem-pto { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 10px; vertical-align: middle; }
.sem-marca { width: 8px; height: 8px; border-radius: 50%; background: #fff; display: inline-block; }
</style>
"""


def estado(cfg, p):
    """Devuelve 'rojo' / 'amarillo' / 'verde' o None (cae en un hueco de los rangos)."""
    p = round(p, 4)
    for nombre in ("verde", "amarillo", "rojo"):
        if cfg[nombre](p):
            return nombre
    return None


def _tarjeta_html(cfg, p, est, ctx):
    luces = ""
    for nombre in ("rojo", "amarillo", "verde"):
        c = COLORES[nombre]
        if est == nombre:
            luces += (f'<div class="sem-luz" style="background:{c};'
                      f'box-shadow:0 0 22px {c}, 0 0 48px {c}88"></div>')
        else:
            luces += f'<div class="sem-luz" style="background:{c}33"></div>'

    if est:
        etiqueta = f'<div class="sem-estado" style="color:{COLORES[est]}">{NOMBRES[est]}</div>'
    else:
        etiqueta = '<div class="sem-estado" style="color:#9AA3B2">Sin clasificar</div>'

    filas = ""
    for nombre, ref in zip(("rojo", "amarillo", "verde"), cfg["rangos"]):
        texto = str(ctx["celda"](HOJA, ref, "—")).strip().capitalize()
        activa = est == nombre
        marca = '<span class="sem-marca"></span>' if activa else ""
        filas += (f'<tr class="{"act" if activa else ""}">'
                  f'<td style="width:38%"><span class="sem-pto" style="background:{COLORES[nombre]}"></span>{NOMBRES[nombre]}</td>'
                  f'<td>{texto}</td><td style="width:44px;text-align:center">{marca}</td></tr>')

    return (
        '<div class="sem-card">'
        f'<div class="sem-kick">Objetivo {cfg["n"]}</div>'
        f'<div class="sem-titulo">{cfg["titulo"]}</div>'
        f'<div class="sem-fila"><div class="sem-caja">{luces}</div>'
        f'<div class="sem-valor"><div class="sem-num">{p:.1f}%</div>'
        '<div class="sem-lbl">Valor del indicador</div></div></div>'
        f'{etiqueta}<table class="sem-tabla">{filas}</table></div>'
    )


def mostrar(ctx):
    ctx["banner"]("Semaforización")
    st.markdown(CSS, unsafe_allow_html=True)
    st.caption("Estado de cada objetivo según los rangos de la hoja SEMAFORO del Excel. "
               "Cambia el valor de cualquier indicador y el semáforo se actualiza al instante.")

    # --- Valores iniciales (del Excel) ---
    def del_excel(cfg):
        v = ctx["numero"](HOJA, cfg["valor"])
        return round((v or 0.0) * 100, 2)

    for cfg in CONFIG:
        clave = f"sem_val_{cfg['n']}"
        if clave not in st.session_state:
            st.session_state[clave] = del_excel(cfg)

    def restablecer():
        for cfg in CONFIG:
            st.session_state[f"sem_val_{cfg['n']}"] = del_excel(cfg)

    # --- Contadores ---
    estados = {cfg["n"]: estado(cfg, st.session_state[f"sem_val_{cfg['n']}"]) for cfg in CONFIG}
    total = len(CONFIG)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("En verde", f"{sum(e == 'verde' for e in estados.values())} de {total}")
    m2.metric("En amarillo", f"{sum(e == 'amarillo' for e in estados.values())} de {total}")
    m3.metric("En rojo", f"{sum(e == 'rojo' for e in estados.values())} de {total}")
    m4.metric("Sin clasificar", f"{sum(e is None for e in estados.values())} de {total}")

    st.button("↺ Restablecer valores del Excel", on_click=restablecer, key="sem_reset")
    st.write("")

    # --- Tarjetas (2 x 2) ---
    for fila in (CONFIG[:2], CONFIG[2:]):
        cols = st.columns(2, gap="large")
        for col, cfg in zip(cols, fila):
            clave = f"sem_val_{cfg['n']}"
            with col:
                p = st.session_state[clave]
                st.markdown(_tarjeta_html(cfg, p, estado(cfg, p), ctx), unsafe_allow_html=True)
                st.number_input(f"Editar valor · Objetivo {cfg['n']} (%)", min_value=0.0,
                                max_value=100.0, step=0.5, format="%.1f", key=clave)
                st.write("")

    st.caption("Los valores que edites aquí no se guardan en el Excel: al recargar la página "
               "o pulsar «Restablecer» se vuelve a los valores de la hoja SEMAFORO.")

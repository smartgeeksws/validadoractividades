import html
import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Nexo | Seguimiento académico", page_icon="✦", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root{--ink:#17211b;--muted:#6b746f;--brand:#176b4d;--mint:#e8f5ef;--sand:#f7f6f1;--line:#e3e7e3}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:var(--sand);color:var(--ink)}
h1,h2,h3{font-family:'Manrope',sans-serif!important;letter-spacing:-.035em}.block-container{max-width:1240px;padding:2rem 3rem 3rem}
header[data-testid="stHeader"]{background:transparent}#MainMenu,footer{visibility:hidden}
section[data-testid="stSidebar"]{background:#123f31;border:0}section[data-testid="stSidebar"] .block-container{padding:2rem 1.35rem}
section[data-testid="stSidebar"] *{color:#f4fbf7}section[data-testid="stSidebar"] div[role="radiogroup"] label{padding:.72rem .8rem;border-radius:12px}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:#ffffff14}
.brand{padding:.2rem .25rem 2rem}.brand-mark{display:grid;place-items:center;width:42px;height:42px;border-radius:13px;background:#d6f36a;color:#123f31;font:800 22px Manrope;margin-bottom:.8rem}
.brand-name{font:800 1.35rem Manrope;color:#fff}.brand-copy{color:#b7d1c7;font-size:.82rem}.sidebar-foot{color:#9ab9ad;font-size:.76rem;padding:2rem .25rem 0}
.hero{position:relative;overflow:hidden;padding:2.4rem 2.6rem;border-radius:26px;background:linear-gradient(120deg,#174f3d,#1f7657);color:#fff;box-shadow:0 18px 44px #11473424;margin-bottom:1.5rem}
.hero:after{content:'';position:absolute;width:280px;height:280px;right:-70px;top:-110px;border-radius:50%;background:#d6f36a29}
.hero h1{color:#fff;font-size:clamp(2rem,4vw,3.25rem);line-height:1.02;margin:.35rem 0 .65rem;max-width:760px}.hero p{color:#dcebe5;max-width:650px;margin:0}
.eyebrow{color:#d6f36a;text-transform:uppercase;letter-spacing:.14em;font-size:.72rem;font-weight:700}
div[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid var(--line)!important;border-radius:20px;box-shadow:0 7px 24px #192b220b}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:18px;padding:1rem 1.15rem;box-shadow:0 7px 20px #192b220a}
div[data-testid="stMetricLabel"]{color:var(--muted)}div[data-testid="stMetricValue"]{color:var(--ink);font-family:Manrope}
.section-title{font:700 1.35rem Manrope;color:var(--ink);margin:1.7rem 0 .25rem}.section-copy{color:var(--muted);margin-bottom:1.2rem;font-size:.92rem}
.status-pill{display:inline-flex;align-items:center;gap:.4rem;border-radius:999px;padding:.35rem .7rem;font-size:.77rem;font-weight:700;white-space:nowrap}.status-pill:before{content:'';width:7px;height:7px;border-radius:50%;background:currentColor}
.s-none{background:#f5eeee;color:#a64b4b}.s-start{background:#fff2dd;color:#a66716}.s-progress{background:#eef0ff;color:#575ac8}.s-done{background:var(--mint);color:var(--brand)}
.activity-meta{color:#87908b;font-size:.78rem}.empty{text-align:center;padding:2.3rem;border:1px dashed #cad0cb;border-radius:18px;background:#ffffff8c;color:var(--muted)}
.stButton>button{border:0;border-radius:12px;font-weight:700;min-height:2.8rem;transition:.15s}.stButton>button[kind="primary"]{background:var(--brand);color:#fff;box-shadow:0 8px 18px #176b4d2e}.stButton>button:hover{transform:translateY(-1px);border:0}
.stTextInput input,.stTextArea textarea,div[data-baseweb="select"]>div{border-radius:12px!important;border-color:#dfe3df!important;background:#fff!important}
.stTabs [data-baseweb="tab-list"]{gap:.4rem;background:#eceeea;padding:.35rem;border-radius:14px;width:fit-content}.stTabs [data-baseweb="tab"]{border-radius:10px;padding:.45rem 1rem}.stTabs [aria-selected="true"]{background:#fff;box-shadow:0 2px 8px #0000000f}.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:16px;overflow:hidden}@media(max-width:700px){.block-container{padding:1.2rem 1rem 2rem}.hero{padding:1.7rem 1.4rem;border-radius:20px}}
</style>""", unsafe_allow_html=True)


def conectar():
    return sqlite3.connect("actividades.db", check_same_thread=False)


def crear_base_datos():
    with conectar() as conexion:
        conexion.execute("""CREATE TABLE IF NOT EXISTS actividades (id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT NOT NULL,descripcion TEXT,fecha_creacion TEXT)""")
        conexion.execute("""CREATE TABLE IF NOT EXISTS estudiantes (id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT UNIQUE NOT NULL)""")
        conexion.execute("""CREATE TABLE IF NOT EXISTS estados (id INTEGER PRIMARY KEY AUTOINCREMENT,estudiante_id INTEGER,actividad_id INTEGER,estado TEXT,fecha_actualizacion TEXT,UNIQUE(estudiante_id,actividad_id),FOREIGN KEY(estudiante_id) REFERENCES estudiantes(id),FOREIGN KEY(actividad_id) REFERENCES actividades(id))""")


def crear_actividad(nombre, descripcion):
    with conectar() as conexion:
        conexion.execute("INSERT INTO actividades (nombre,descripcion,fecha_creacion) VALUES (?,?,?)", (nombre, descripcion, datetime.now().strftime("%Y-%m-%d %H:%M")))


def obtener_actividades():
    with conectar() as conexion:
        return pd.read_sql_query("SELECT * FROM actividades ORDER BY id DESC", conexion)


def registrar_estudiante(nombre):
    with conectar() as conexion:
        conexion.execute("INSERT OR IGNORE INTO estudiantes(nombre) VALUES (?)", (nombre,))
        return conexion.execute("SELECT id FROM estudiantes WHERE nombre=?", (nombre,)).fetchone()[0]


def obtener_estado(estudiante_id, actividad_id):
    with conectar() as conexion:
        resultado = conexion.execute("SELECT estado FROM estados WHERE estudiante_id=? AND actividad_id=?", (estudiante_id, actividad_id)).fetchone()
    return resultado[0] if resultado else "No iniciada"


def actualizar_estado(estudiante_id, actividad_id, estado):
    with conectar() as conexion:
        conexion.execute("""INSERT INTO estados(estudiante_id,actividad_id,estado,fecha_actualizacion) VALUES(?,?,?,?) ON CONFLICT(estudiante_id,actividad_id) DO UPDATE SET estado=excluded.estado,fecha_actualizacion=excluded.fecha_actualizacion""", (estudiante_id, actividad_id, estado, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


def obtener_seguimiento():
    with conectar() as conexion:
        return pd.read_sql_query("""SELECT estudiantes.nombre AS estudiante,actividades.nombre AS actividad,estados.estado,estados.fecha_actualizacion FROM estados INNER JOIN estudiantes ON estudiantes.id=estados.estudiante_id INNER JOIN actividades ON actividades.id=estados.actividad_id ORDER BY actividades.id DESC,estudiantes.nombre ASC""", conexion)


def encabezado(etiqueta, titulo, descripcion):
    st.markdown(f'<div class="hero"><div class="eyebrow">{html.escape(etiqueta)}</div><h1>{html.escape(titulo)}</h1><p>{html.escape(descripcion)}</p></div>', unsafe_allow_html=True)


def titulo_seccion(titulo, descripcion=""):
    st.markdown(f'<div class="section-title">{html.escape(titulo)}</div><div class="section-copy">{html.escape(descripcion)}</div>', unsafe_allow_html=True)


def estado_badge(estado):
    clase = {"No iniciada":"s-none", "Iniciada":"s-start", "En proceso":"s-progress", "Terminada":"s-done"}.get(estado, "s-none")
    return f'<span class="status-pill {clase}">{html.escape(estado)}</span>'


crear_base_datos()
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-mark">N</div><div class="brand-name">Nexo</div><div class="brand-copy">Tu espacio de aprendizaje</div></div>', unsafe_allow_html=True)
    st.caption("ESPACIO DE TRABAJO")
    rol = st.radio("Elige cómo ingresar", ["Inicio", "Docente", "Estudiante"], label_visibility="collapsed")
    st.markdown('<div class="sidebar-foot">Seguimiento académico · Simple, claro y en tiempo real.</div>', unsafe_allow_html=True)

if rol == "Docente":
    encabezado("Panel docente", "Organiza, acompaña y celebra el progreso.", "Crea actividades y consulta el avance del grupo desde un solo lugar.")
    tab1, tab2 = st.tabs(["Nueva actividad", "Seguimiento"])
    with tab1:
        titulo_seccion("Crear una actividad", "Prepara una nueva tarea para compartir con tus estudiantes.")
        with st.container(border=True):
            c1, c2 = st.columns([1, 1.35], gap="large")
            with c1:
                nombre_actividad = st.text_input("Nombre de la actividad", placeholder="Ej. Calculadora de calorías")
            with c2:
                descripcion = st.text_area("Descripción", placeholder="Explica brevemente el objetivo y los entregables...", height=120)
            if st.button("Publicar actividad", type="primary", use_container_width=True):
                if not nombre_actividad.strip():
                    st.error("Escribe un nombre para la actividad.")
                else:
                    crear_actividad(nombre_actividad.strip(), descripcion.strip())
                    st.toast("Actividad publicada correctamente", icon="✅")
                    st.rerun()
        actividades = obtener_actividades()
        titulo_seccion("Actividades publicadas", f"{len(actividades)} actividades disponibles para el grupo.")
        if actividades.empty:
            st.markdown('<div class="empty">Aún no hay actividades. Crea la primera para comenzar.</div>', unsafe_allow_html=True)
        for _, actividad in actividades.iterrows():
            with st.container(border=True):
                texto, fecha = st.columns([4, 1])
                with texto:
                    st.subheader(actividad["nombre"])
                    st.write(actividad["descripcion"] or "Sin descripción adicional.")
                with fecha:
                    st.markdown("<div class='activity-meta'>PUBLICADA</div>", unsafe_allow_html=True)
                    st.caption(actividad["fecha_creacion"])
    with tab2:
        seguimiento = obtener_seguimiento()
        titulo_seccion("Vista general", "Consulta el ritmo del grupo y detecta dónde hace falta acompañamiento.")
        if seguimiento.empty:
            st.markdown('<div class="empty">El tablero se llenará cuando los estudiantes registren su avance.</div>', unsafe_allow_html=True)
        else:
            filtro = st.selectbox("Actividad", ["Todas"] + seguimiento["actividad"].dropna().unique().tolist())
            vista = seguimiento if filtro == "Todas" else seguimiento[seguimiento["actividad"] == filtro]
            conteos = vista["estado"].value_counts()
            for col, estado, icono in zip(st.columns(4), ["No iniciada","Iniciada","En proceso","Terminada"], ["○","◔","◑","●"]):
                col.metric(f"{icono} {estado}", int(conteos.get(estado, 0)))
            titulo_seccion("Actividad reciente", f"{len(vista)} registros en la selección actual.")
            for _, fila in vista.iterrows():
                with st.container(border=True):
                    a, b, c, d = st.columns([2, 3, 1.4, 1.6])
                    a.markdown(f"**{fila['estudiante']}**"); b.write(fila["actividad"])
                    c.markdown(estado_badge(fila["estado"]), unsafe_allow_html=True); d.caption(fila["fecha_actualizacion"])
            with st.expander("Ver tabla completa"):
                tabla = vista.rename(columns={"estudiante":"Estudiante","actividad":"Actividad","estado":"Estado","fecha_actualizacion":"Última actualización"})
                st.dataframe(tabla, use_container_width=True, hide_index=True)

elif rol == "Estudiante":
    encabezado("Espacio del estudiante", "Avanza a tu ritmo. Tu progreso, siempre visible.", "Revisa tus actividades y actualiza cada etapa en unos pocos clics.")
    nombre = st.text_input("Tu nombre completo", placeholder="Ej. Juan Pérez")
    if nombre.strip():
        estudiante_id = registrar_estudiante(nombre.strip())
        actividades = obtener_actividades()
        titulo_seccion(f"Hola, {nombre.strip().split()[0]}", "Estas son las actividades disponibles para ti.")
        if actividades.empty:
            st.markdown('<div class="empty">Tu docente aún no ha publicado actividades.</div>', unsafe_allow_html=True)
        for _, actividad in actividades.iterrows():
            actividad_id = int(actividad["id"]); estado_actual = obtener_estado(estudiante_id, actividad_id)
            with st.container(border=True):
                cabecera, insignia = st.columns([4, 1])
                with cabecera:
                    st.subheader(actividad["nombre"]); st.write(actividad["descripcion"] or "Sin descripción adicional.")
                insignia.markdown(estado_badge(estado_actual), unsafe_allow_html=True)
                selector, boton = st.columns([3, 1]); opciones = ["No iniciada","Iniciada","En proceso","Terminada"]
                with selector:
                    nuevo_estado = st.selectbox("Actualizar progreso", opciones, index=opciones.index(estado_actual), key=f"estado_{actividad_id}")
                with boton:
                    st.write("")
                    if st.button("Guardar", key=f"guardar_{actividad_id}", type="primary", use_container_width=True):
                        actualizar_estado(estudiante_id, actividad_id, nuevo_estado)
                        st.toast("Progreso actualizado", icon="✅"); st.rerun()
else:
    encabezado("Seguimiento académico", "Todo el aprendizaje, en un mismo lugar.", "Una experiencia sencilla para crear actividades, acompañar avances y mantener al grupo conectado.")
    titulo_seccion("¿Cómo funciona?", "Selecciona tu perfil en el menú lateral para entrar a tu espacio.")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            st.markdown("### ◇ Para docentes"); st.write("Publica actividades, revisa el avance del grupo y encuentra rápidamente quién necesita apoyo."); st.caption("CREAR · ORGANIZAR · ACOMPAÑAR")
    with c2:
        with st.container(border=True):
            st.markdown("### ○ Para estudiantes"); st.write("Consulta tus actividades y actualiza tu progreso desde una vista clara y sin distracciones."); st.caption("CONSULTAR · AVANZAR · COMPLETAR")

st.markdown("<div style='height:2rem'></div><div class='activity-meta'>© 2026 Nexo · Seguimiento académico</div>", unsafe_allow_html=True)

import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Seguimiento de Actividades",
    page_icon="📚",
    layout="wide"
)

# ============================================================
# BASE DE DATOS
# ============================================================

def conectar():
    return sqlite3.connect(
        "actividades.db",
        check_same_thread=False
    )


def crear_base_datos():

    conexion = conectar()
    cursor = conexion.cursor()

    # Tabla de actividades
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            fecha_creacion TEXT
        )
    """)

    # Tabla de estudiantes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL
        )
    """)

    # Tabla de estados
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            estudiante_id INTEGER,
            actividad_id INTEGER,
            estado TEXT,
            fecha_actualizacion TEXT,
            UNIQUE(estudiante_id, actividad_id),
            FOREIGN KEY(estudiante_id)
                REFERENCES estudiantes(id),
            FOREIGN KEY(actividad_id)
                REFERENCES actividades(id)
        )
    """)

    conexion.commit()
    conexion.close()


crear_base_datos()

# ============================================================
# FUNCIONES
# ============================================================

def crear_actividad(nombre, descripcion):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO actividades
        (nombre, descripcion, fecha_creacion)
        VALUES (?, ?, ?)
    """, (
        nombre,
        descripcion,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conexion.commit()
    conexion.close()


def obtener_actividades():

    conexion = conectar()

    df = pd.read_sql_query(
        """
        SELECT *
        FROM actividades
        ORDER BY id DESC
        """,
        conexion
    )

    conexion.close()

    return df


def registrar_estudiante(nombre):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO estudiantes(nombre)
        VALUES (?)
    """, (nombre,))

    conexion.commit()

    cursor.execute("""
        SELECT id
        FROM estudiantes
        WHERE nombre = ?
    """, (nombre,))

    estudiante = cursor.fetchone()

    conexion.close()

    return estudiante[0]


def obtener_estado(estudiante_id, actividad_id):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT estado
        FROM estados
        WHERE estudiante_id = ?
        AND actividad_id = ?
    """, (
        estudiante_id,
        actividad_id
    ))

    resultado = cursor.fetchone()

    conexion.close()

    if resultado:
        return resultado[0]

    return "No iniciada"


def actualizar_estado(
    estudiante_id,
    actividad_id,
    estado
):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO estados (
            estudiante_id,
            actividad_id,
            estado,
            fecha_actualizacion
        )
        VALUES (?, ?, ?, ?)

        ON CONFLICT(estudiante_id, actividad_id)
        DO UPDATE SET
            estado = excluded.estado,
            fecha_actualizacion =
                excluded.fecha_actualizacion
    """, (
        estudiante_id,
        actividad_id,
        estado,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conexion.commit()
    conexion.close()


def obtener_seguimiento():

    conexion = conectar()

    df = pd.read_sql_query("""
        SELECT
            estudiantes.nombre AS estudiante,
            actividades.nombre AS actividad,
            estados.estado,
            estados.fecha_actualizacion
        FROM estados

        INNER JOIN estudiantes
        ON estudiantes.id = estados.estudiante_id

        INNER JOIN actividades
        ON actividades.id = estados.actividad_id

        ORDER BY
            actividades.id DESC,
            estudiantes.nombre ASC
    """, conexion)

    conexion.close()

    return df


# ============================================================
# ENCABEZADO
# ============================================================

st.title("📚 Seguimiento de Actividades")

st.write(
    "Sistema para visualizar en tiempo real "
    "el avance de los estudiantes."
)

st.divider()

# ============================================================
# SELECCIÓN DE ROL
# ============================================================

rol = st.sidebar.selectbox(
    "Ingresar como",
    [
        "Seleccionar...",
        "👨‍🏫 Docente",
        "👨‍🎓 Estudiante"
    ]
)

# ============================================================
# PANEL DOCENTE
# ============================================================

if rol == "👨‍🏫 Docente":

    st.header("👨‍🏫 Panel del docente")

    tab1, tab2 = st.tabs([
        "➕ Crear actividad",
        "📊 Seguimiento"
    ])

    # --------------------------------------------------------
    # CREAR ACTIVIDAD
    # --------------------------------------------------------

    with tab1:

        st.subheader("Crear nueva actividad")

        nombre_actividad = st.text_input(
            "Nombre de la actividad",
            placeholder="Ejemplo: Calculadora de calorías"
        )

        descripcion = st.text_area(
            "Descripción",
            placeholder=(
                "Describe qué debe realizar "
                "el estudiante..."
            )
        )

        if st.button(
            "Crear actividad",
            type="primary"
        ):

            if nombre_actividad.strip() == "":

                st.error(
                    "Debes escribir un nombre para "
                    "la actividad."
                )

            else:

                crear_actividad(
                    nombre_actividad,
                    descripcion
                )

                st.success(
                    "✅ Actividad creada correctamente."
                )

                st.rerun()

        # ----------------------------------------------------
        # ACTIVIDADES EXISTENTES
        # ----------------------------------------------------

        st.divider()

        st.subheader("Actividades creadas")

        actividades = obtener_actividades()

        if actividades.empty:

            st.info(
                "Todavía no se han creado actividades."
            )

        else:

            for _, actividad in actividades.iterrows():

                with st.container(border=True):

                    st.markdown(
                        f"### 📌 {actividad['nombre']}"
                    )

                    st.write(
                        actividad["descripcion"]
                    )

                    st.caption(
                        f"Creada: "
                        f"{actividad['fecha_creacion']}"
                    )

    # --------------------------------------------------------
    # PANEL DE SEGUIMIENTO
    # --------------------------------------------------------

    with tab2:

        st.subheader(
            "📊 Estado de los estudiantes"
        )

        seguimiento = obtener_seguimiento()

        if seguimiento.empty:

            st.info(
                "Aún ningún estudiante ha registrado "
                "avance."
            )

        else:

            actividad_seleccionada = st.selectbox(
                "Filtrar por actividad",
                [
                    "Todas"
                ] + seguimiento[
                    "actividad"
                ].unique().tolist()
            )

            if actividad_seleccionada != "Todas":

                seguimiento = seguimiento[
                    seguimiento["actividad"]
                    == actividad_seleccionada
                ]

            # ------------------------------------------------
            # INDICADORES
            # ------------------------------------------------

            total = len(seguimiento)

            no_iniciada = len(
                seguimiento[
                    seguimiento["estado"]
                    == "No iniciada"
                ]
            )

            iniciadas = len(
                seguimiento[
                    seguimiento["estado"]
                    == "Iniciada"
                ]
            )

            proceso = len(
                seguimiento[
                    seguimiento["estado"]
                    == "En proceso"
                ]
            )

            terminadas = len(
                seguimiento[
                    seguimiento["estado"]
                    == "Terminada"
                ]
            )

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "🔴 No iniciadas",
                    no_iniciada
                )

            with col2:

                st.metric(
                    "🟠 Iniciadas",
                    iniciadas
                )

            with col3:

                st.metric(
                    "🟡 En proceso",
                    proceso
                )

            with col4:

                st.metric(
                    "🟢 Terminadas",
                    terminadas
                )

            st.divider()

            # ------------------------------------------------
            # TABLERO VISUAL
            # ------------------------------------------------

            st.subheader("Estado general")

            for _, fila in seguimiento.iterrows():

                estado = fila["estado"]

                if estado == "Terminada":

                    icono = "🟢"

                elif estado == "En proceso":

                    icono = "🟡"

                elif estado == "Iniciada":

                    icono = "🟠"

                else:

                    icono = "🔴"

                with st.container(border=True):

                    col1, col2, col3, col4 = st.columns(
                        [2, 3, 2, 2]
                    )

                    with col1:

                        st.write(
                            f"👨‍🎓 **{fila['estudiante']}**"
                        )

                    with col2:

                        st.write(
                            f"📚 {fila['actividad']}"
                        )

                    with col3:

                        st.write(
                            f"{icono} **{estado}**"
                        )

                    with col4:

                        st.caption(
                            fila[
                                "fecha_actualizacion"
                            ]
                        )

            st.divider()

            # ------------------------------------------------
            # TABLA
            # ------------------------------------------------

            st.subheader("Tabla general")

            tabla = seguimiento.copy()

            tabla["Estado"] = tabla["estado"].map({
                "No iniciada": "🔴 No iniciada",
                "Iniciada": "🟠 Iniciada",
                "En proceso": "🟡 En proceso",
                "Terminada": "🟢 Terminada"
            })

            tabla = tabla[
                [
                    "estudiante",
                    "actividad",
                    "Estado",
                    "fecha_actualizacion"
                ]
            ]

            tabla.columns = [
                "Estudiante",
                "Actividad",
                "Estado",
                "Última actualización"
            ]

            st.dataframe(
                tabla,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# PANEL DEL ESTUDIANTE
# ============================================================

elif rol == "👨‍🎓 Estudiante":

    st.header("👨‍🎓 Panel del estudiante")

    nombre = st.text_input(
        "Escribe tu nombre completo",
        placeholder="Ejemplo: Juan Pérez"
    )

    if nombre.strip():

        estudiante_id = registrar_estudiante(
            nombre.strip()
        )

        st.success(
            f"Bienvenido(a), {nombre}"
        )

        st.divider()

        st.subheader(
            "📚 Actividades disponibles"
        )

        actividades = obtener_actividades()

        if actividades.empty:

            st.info(
                "El docente aún no ha creado actividades."
            )

        else:

            for _, actividad in actividades.iterrows():

                actividad_id = int(
                    actividad["id"]
                )

                estado_actual = obtener_estado(
                    estudiante_id,
                    actividad_id
                )

                with st.container(border=True):

                    st.markdown(
                        f"### 📌 {actividad['nombre']}"
                    )

                    st.write(
                        actividad["descripcion"]
                    )

                    # ----------------------------------------
                    # MOSTRAR ESTADO
                    # ----------------------------------------

                    if estado_actual == "Terminada":

                        st.success(
                            "🟢 Estado actual: TERMINADA"
                        )

                    elif estado_actual == "En proceso":

                        st.warning(
                            "🟡 Estado actual: EN PROCESO"
                        )

                    elif estado_actual == "Iniciada":

                        st.info(
                            "🟠 Estado actual: INICIADA"
                        )

                    else:

                        st.error(
                            "🔴 Estado actual: NO INICIADA"
                        )

                    # ----------------------------------------
                    # CAMBIAR ESTADO
                    # ----------------------------------------

                    nuevo_estado = st.selectbox(
                        "Actualizar estado",
                        [
                            "No iniciada",
                            "Iniciada",
                            "En proceso",
                            "Terminada"
                        ],
                        index=[
                            "No iniciada",
                            "Iniciada",
                            "En proceso",
                            "Terminada"
                        ].index(
                            estado_actual
                        ),
                        key=f"estado_{actividad_id}"
                    )

                    if st.button(
                        "Guardar estado",
                        key=f"guardar_{actividad_id}",
                        type="primary"
                    ):

                        actualizar_estado(
                            estudiante_id,
                            actividad_id,
                            nuevo_estado
                        )

                        st.success(
                            "Estado actualizado."
                        )

                        st.rerun()


# ============================================================
# PANTALLA INICIAL
# ============================================================

else:

    st.info(
        "👈 Selecciona en el menú lateral si "
        "ingresas como docente o estudiante."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("👨‍🏫 Docente")

        st.write("""
        El docente puede:

        - Crear actividades.
        - Escribir la descripción.
        - Ver qué estudiantes participaron.
        - Consultar el avance.
        - Ver quién terminó.
        - Filtrar por actividad.
        """)

    with col2:

        st.subheader("👨‍🎓 Estudiante")

        st.write("""
        El estudiante puede:

        - Escribir su nombre.
        - Ver las actividades disponibles.
        - Marcar una actividad como iniciada.
        - Cambiarla a en proceso.
        - Marcarla como terminada.
        """)

st.divider()

st.caption(
    "Sistema de Seguimiento de Actividades Académicas"
)
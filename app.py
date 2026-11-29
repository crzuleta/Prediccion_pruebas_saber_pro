import streamlit as st
import pandas as pd
import pickle
import hashlib
from pathlib import Path

# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Predicción de puntaje promedio en pruebas Saber Pro",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# 2. CARGA DEL MODELO
# ============================================================

RUTA_MODELO = Path(__file__).parent / "modelo_tree_reg.pkl"

try:
    with open(RUTA_MODELO, "rb") as archivo:
        modelo = pickle.load(archivo)

except FileNotFoundError:
    st.error("No se encontró el archivo modelo.pkl. Verifica que esté en la misma carpeta que app.py.")
    st.stop()

except Exception as error:
    st.error(f"No fue posible cargar el modelo: {error}")
    st.stop()

# ============================================================
# 3. VARIABLES DEL MODELO
# ============================================================

VARIABLE_EDAD = "ESTU_EDAD_ANIO_PRESENTACION"

EDAD_MIN = 18
EDAD_MAX = 80
EDAD_DEFAULT = 25

VARIABLE_OBJETIVO = "ESTU_PUNTAJE_PROMEDIO"

COLUMNAS_MODELO = [
    "ESTU_VALORMATRICULAUNIVERSIDAD",
    "INST_CARACTER_ACADEMICO",
    "INST_ORIGEN",
    "ESTU_EDAD_ANIO_PRESENTACION",
    "ESTU_INST_DEPARTAMENTO",
    "ESTU_PRGM_ACADEMICO",
    "ESTU_PAGOMATRICULABECA",
    "ESTU_HORASSEMANATRABAJA",
    "FAMI_ESTRATOVIVIENDA",
    "FAMI_EDUCACIONPADRE"
]

# ============================================================
# 4. CATEGORÍAS DE LAS VARIABLES
# ============================================================

VARIABLES_CATEGORICAS = {

    "ESTU_VALORMATRICULAUNIVERSIDAD": [
        "Mas_de_7_millones",
        "No_pago_matricula",
        "Entre_4_millones_y_menos_de_5_5_millones",
        "Menos_de_500_mil",
        "Entre_2_5_millones_y_menos_de_4_millones",
        "Entre_5_5_millones_y_menos_de_7_millones",
        "Entre_1_millon_y_menos_de_2_5_millones",
        "Entre_500_mil_y_menos_de_1_millon"
    ],

    "INST_CARACTER_ACADEMICO": [
        "UNIVERSIDAD",
        "INSTITUCION_UNIVERSITARIA",
        "TECNICA_PROFESIONAL",
        "INSTITUCION_TECNOLOGICA"
    ],

    "INST_ORIGEN": [
        "NO_OFICIAL_-_CORPORACION",
        "NO_OFICIAL_-_FUNDACION",
        "OFICIAL_DEPARTAMENTAL",
        "OFICIAL_NACIONAL",
        "OFICIAL_MUNICIPAL"
    ],

    "ESTU_INST_DEPARTAMENTO": [
        "BOGOTA",
        "ANTIOQUIA",
        "VALLE",
        "ATLANTICO",
        "SANTANDER"
    ],

    "ESTU_PRGM_ACADEMICO": [
        "PSICOLOGIA",
        "DERECHO",
        "ADMINISTRACION_DE_EMPRESAS",
        "JURISPRUDENCIA",
        "ECONOMIA",
        "NEGOCIOS_INTERNACIONALES",
        "CONTADURIA_PUBLICA",
        "CIENCIA_POLITICA",
        "ADMINISTRACION_DE_NEGOCIOS_INTERNACIONALES",
        "MERCADEO_Y_PUBLICIDAD",
        "TRABAJO_SOCIAL",
        "ADMINISTRACION_DE_NEGOCIOS",
        "MERCADEO",
        "COMERCIO_INTERNACIONAL",
        "RELACIONES_INTERNACIONALES",
        "SOCIOLOGIA",
        "ADMINISTRACION_FINANCIERA"
    ],

    "ESTU_PAGOMATRICULABECA": [
        "No",
        "Si"
    ],

    "ESTU_HORASSEMANATRABAJA": [
        "0",
        "Mas_de_30_horas",
        "Menos_de_10_horas",
        "Entre_11_y_20_horas",
        "Entre_21_y_30_horas"
    ],

    "FAMI_ESTRATOVIVIENDA": [
        "Estrato_6",
        "Estrato_5",
        "Estrato_2",
        "Estrato_3",
        "Estrato_4",
        "Estrato_1",
        "Sin_Estrato"
    ],

    "FAMI_EDUCACIONPADRE": [
        "Postgrado",
        "Educacion_profesional_completa",
        "Secundaria_(Bachillerato)_completa",
        "Primaria_incompleta",
        "Educacion_profesional_incompleta",
        "Primaria_completa",
        "Tecnica_o_tecnologica_incompleta",
        "Tecnica_o_tecnologica_completa",
        "No_sabe",
        "Secundaria_(Bachillerato)_incompleta",
        "No_Aplica",
        "Ninguno"
    ]
}

# ============================================================
# 5. NOMBRES AMIGABLES PARA LA INTERFAZ
# ============================================================

NOMBRES_VARIABLES = {
    "ESTU_VALORMATRICULAUNIVERSIDAD": "Valor matrícula",
    "INST_CARACTER_ACADEMICO": "Carácter académico de la institución",
    "INST_ORIGEN": "Origen de la institución",
    "ESTU_EDAD_ANIO_PRESENTACION": "Edad del estudiante",
    "ESTU_INST_DEPARTAMENTO": "Departamento de la institución",
    "ESTU_PRGM_ACADEMICO": "Programa académico",
    "ESTU_PAGOMATRICULABECA": "Estudiante becado",
    "ESTU_HORASSEMANATRABAJA": "Horas de trabajo a la semana",
    "FAMI_ESTRATOVIVIENDA": "Estrato de la vivienda",
    "FAMI_EDUCACIONPADRE": "Nivel de educación del padre"
}

# ============================================================
# 6. ESTILOS CSS
# ============================================================

st.markdown("""
<style>

/* Fondo general */
.stApp {
    background-color: #071B33;
    color: #FFFFFF;
}

/* Contenedor principal */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* Textos generales */
h1, h2, h3, h4, p, label {
    color: #FFFFFF;
}

/* Texto de los widgets */
.stMarkdown, .stCaption {
    color: #FFFFFF;
}

/* Selectbox */
div[data-baseweb="select"] > div {
    background-color: #102B49;
    border-color: #54708D;
}

div[data-baseweb="select"] span {
    color: #FFFFFF;
}

/* Opciones desplegables */
ul[data-testid="stSelectboxVirtualDropdown"] {
    background-color: #102B49;
}

li[role="option"] {
    color: #FFFFFF;
    background-color: #102B49;
}

/* Slider */
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:nth-child(2) {
    background-color: #A8E600 !important;
}

div[data-testid="stSlider"] [role="slider"] {
    background-color: #A8E600 !important;
    border-color: #A8E600 !important;
}

/* Selector de modalidad */
div[data-testid="stRadio"] label {
    background-color: #102B49;
    border: 1px solid #54708D;
    border-radius: 10px;
    padding: 12px 20px;
}

div[data-testid="stRadio"] label:has(input:checked) {
    background-color: #A8E600 !important;
    border-color: #A8E600 !important;
}

div[data-testid="stRadio"] label:has(input:checked) p,
div[data-testid="stRadio"] label:has(input:checked) span {
    color: #071B33 !important;
    font-weight: bold;
}

/* Botones generales */
div.stButton > button,
div.stDownloadButton > button {
    background-color: #A8E600 !important;
    color: #071B33 !important;
    border: 1px solid #A8E600 !important;
    border-radius: 8px;
    font-weight: bold;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background-color: #C2FF26 !important;
    color: #071B33 !important;
}

/* Área de carga de archivos */
div[data-testid="stFileUploader"] {
    background-color: #102B49 !important;
    border-radius: 10px;
    padding: 12px;
}

/* Recuadro interno del cargador */
div[data-testid="stFileUploader"] section {
    background-color: #102B49 !important;
    border: 1px dashed #A8E600 !important;
    border-radius: 10px;
}

/* Textos del cargador */
div[data-testid="stFileUploader"] section,
div[data-testid="stFileUploader"] section span,
div[data-testid="stFileUploader"] section small,
div[data-testid="stFileUploader"] label,
div[data-testid="stFileUploader"] p {
    color: #FFFFFF !important;
}

/* Botón Examinar archivos */
div[data-testid="stFileUploader"] section button {
    background-color: #A8E600 !important;
    color: #071B33 !important;
    border: 1px solid #A8E600 !important;
    border-radius: 7px;
    font-weight: bold;
}

/* Recuadros informativos */
div[data-testid="stAlert"] {
    background-color: #DCEAF5 !important;
    border: 1px solid #A8E600 !important;
    border-radius: 8px;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #071B33 !important;
}

/* Métricas */
div[data-testid="stMetric"] {
    background-color: #102B49;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #34516F;
}

div[data-testid="stMetric"] label {
    color: #CBD5E1 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #A8E600 !important;
}

/* Separadores */
hr {
    border-color: #34516F;
}

/* Fondo de la barra superior nativa de Streamlit */
header[data-testid="stHeader"] {
    background-color: #071B33 !important;
}

/* Barra de herramientas superior */
div[data-testid="stToolbar"] {
    background-color: #071B33 !important;
}

/* Contenedor principal */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #071B33 !important;
}

/* Evitar fondo blanco en el espacio superior */
[data-testid="stHeader"] {
    background-color: #071B33 !important;
}
/* Resultado de predicción */
div[data-testid="stMetric"] {
    background-color: #102B49 !important;
    border: 1px solid #A8E600 !important;
    border-radius: 12px !important;
    padding: 20px !important;
}

div[data-testid="stMetricLabel"] {
    color: #FFFFFF !important;
}

div[data-testid="stMetricValue"] {
    color: #A8E600 !important;
    font-size: 40px !important;
}

/* Pie de página */
</style>

""", unsafe_allow_html=True)

# ============================================================
# 7. ENCABEZADO
# ============================================================

st.markdown(
    """
    <div></div>
    """,
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns([1, 5, 1])

with col2:
    st.title("🧠 Predicción de puntaje promedio en pruebas Saber Pro")
    st.caption("Modelo de predicción basado en un Árbol de regresión")

st.divider()

# ============================================================
# 8. SELECCIÓN DE MODALIDAD
# ============================================================

st.subheader("Selecciona el tipo de predicción")

modo = st.radio(
    label="Modalidad de predicción",
    options=[
        "Predicción individual",
        "Predicción masiva (CSV)"
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="modo_prediccion"
)

st.divider()

# ============================================================
# 9. PREDICCIÓN INDIVIDUAL
# ============================================================

if modo == "Predicción individual":

    st.subheader("Características del estudiante")

    st.write(
        "Completa las características para estimar el puntaje promedio."
    )

    col1, col2 = st.columns(2, gap="large")

    datos = {}

    # --------------------------------------------------------
    # Columna izquierda: edad + cuatro variables categóricas
    # --------------------------------------------------------

    with col1:

        edad = st.slider(
            label=NOMBRES_VARIABLES[VARIABLE_EDAD],
            min_value=EDAD_MIN,
            max_value=EDAD_MAX,
            value=EDAD_DEFAULT,
            step=1,
            key="edad_individual"
        )

        datos[VARIABLE_EDAD] = edad

        primeras_variables = list(VARIABLES_CATEGORICAS.items())[:4]

        for variable, categorias in primeras_variables:

            datos[variable] = st.selectbox(
                label=NOMBRES_VARIABLES[variable],
                options=categorias,
                key=f"individual_{variable}"
            )

    # --------------------------------------------------------
    # Columna derecha: cinco variables categóricas restantes
    # --------------------------------------------------------

    with col2:

        restantes_variables = list(VARIABLES_CATEGORICAS.items())[4:]

        for variable, categorias in restantes_variables:

            datos[variable] = st.selectbox(
                label=NOMBRES_VARIABLES[variable],
                options=categorias,
                key=f"individual_{variable}"
            )

    st.divider()

    # --------------------------------------------------------
    # Construcción del DataFrame de predicción
    # --------------------------------------------------------

    df_prediccion = pd.DataFrame(
        [datos],
        columns=COLUMNAS_MODELO
    )

    # --------------------------------------------------------
    # Botón de predicción
    # --------------------------------------------------------

    if st.button(
        "Calcular predicción",
        type="primary",
        use_container_width=True
    ):

        try:

            prediccion = modelo.predict(df_prediccion)

            resultado = float(prediccion[0])

            st.success("Predicción calculada correctamente.")

            st.markdown("### Resultado de la predicción")

            st.metric(
    label="Puntaje promedio estimado",
    value=f"{resultado:.2f}"
)

        except Exception as error:

            st.error(
                f"No fue posible realizar la predicción: {error}"
            )

# ============================================================
# 10. PREDICCIÓN MASIVA MEDIANTE CSV
# ============================================================

elif modo == "Predicción masiva (CSV)":

    st.subheader("Predicción masiva")

    st.write(
        "Carga un archivo CSV con las variables predictoras "
        "para calcular las predicciones de múltiples registros."
    )

    st.info(
        "El archivo debe contener las 10 variables utilizadas "
        "por el modelo. No es necesario incluir la variable objetivo."
    )

    # --------------------------------------------------------
    # Carga del archivo
    # --------------------------------------------------------

    archivo_csv = st.file_uploader(
        "Selecciona el archivo CSV",
        type=["csv"],
        key="archivo_masivo"
    )

    if archivo_csv is not None:

        # Identificar el contenido del archivo para no mostrar
        # resultados anteriores si se carga otro CSV.

        contenido_csv = archivo_csv.getvalue()

        hash_archivo = hashlib.md5(contenido_csv).hexdigest()

        if st.session_state.get("hash_archivo_procesado") != hash_archivo:

            st.session_state.pop("resultado_masivo", None)
            st.session_state.pop("hash_archivo_procesado", None)

        # ----------------------------------------------------
        # Lectura del CSV
        # ----------------------------------------------------

        try:

            try:
                df_masivo = pd.read_csv(
                    archivo_csv,
                    encoding="utf-8-sig"
                )

            except UnicodeDecodeError:

                archivo_csv.seek(0)

                df_masivo = pd.read_csv(
                    archivo_csv,
                    encoding="latin1"
                )

            st.success("Archivo CSV cargado correctamente.")

            st.write("Vista previa del archivo:")

            st.dataframe(
                df_masivo.head(10),
                use_container_width=True
            )

            st.write(
                f"Registros encontrados: **{len(df_masivo):,}**"
            )

            # ------------------------------------------------
            # Validación de columnas
            # ------------------------------------------------

            columnas_faltantes = [
                columna
                for columna in COLUMNAS_MODELO
                if columna not in df_masivo.columns
            ]

            if columnas_faltantes:

                st.error(
                    "El archivo no contiene todas las variables requeridas."
                )

                st.write("Columnas faltantes:")

                for columna in columnas_faltantes:
                    st.write(
                        f"- {NOMBRES_VARIABLES.get(columna, columna)} "
                        f"({columna})"
                    )

            else:

                # --------------------------------------------
                # Preparación de los datos
                # --------------------------------------------

                X_masivo = df_masivo[COLUMNAS_MODELO].copy()

                # Convertir edad a numérica

                X_masivo[VARIABLE_EDAD] = pd.to_numeric(
                    X_masivo[VARIABLE_EDAD],
                    errors="coerce"
                )

                # Limpiar espacios en variables categóricas

                for variable in VARIABLES_CATEGORICAS:

                    X_masivo[variable] = (
                        X_masivo[variable]
                        .astype("string")
                        .str.strip()
                    )

                # --------------------------------------------
                # Validación de valores nulos
                # --------------------------------------------

                columnas_con_nulos = (
                    X_masivo.columns[
                        X_masivo.isnull().any()
                    ].tolist()
                )

                if columnas_con_nulos:

                    st.error(
                        "Se encontraron valores vacíos o inválidos "
                        "en las variables predictoras."
                    )

                    for columna in columnas_con_nulos:

                        cantidad = X_masivo[columna].isnull().sum()

                        st.write(
                            f"- {columna}: {cantidad} registros"
                        )

                else:

                    # ----------------------------------------
                    # Validación de categorías desconocidas
                    # ----------------------------------------

                    categorias_invalidas = {}

                    for variable, categorias_validas in VARIABLES_CATEGORICAS.items():

                        valores_encontrados = set(
                            X_masivo[variable].unique()
                        )

                        valores_invalidos = (
                            valores_encontrados
                            - set(categorias_validas)
                        )

                        if valores_invalidos:

                            categorias_invalidas[variable] = sorted(
                                valores_invalidos
                            )

                    if categorias_invalidas:

                        st.error(
                            "Se encontraron categorías que no están "
                            "contempladas en el modelo."
                        )

                        for variable, valores in categorias_invalidas.items():

                            st.write(
                                f"**{NOMBRES_VARIABLES[variable]}**"
                            )

                            for valor in valores:
                                st.write(f"- {valor}")

                    else:

                        # ------------------------------------
                        # Validación del rango de edad
                        # ------------------------------------

                        edades_invalidas = (
                            (X_masivo[VARIABLE_EDAD] < EDAD_MIN)
                            | (X_masivo[VARIABLE_EDAD] > EDAD_MAX)
                        )

                        if edades_invalidas.any():

                            st.error(
                                f"La edad debe estar entre "
                                f"{EDAD_MIN} y {EDAD_MAX} años."
                            )

                            st.write(
                                "Registros con edad inválida: "
                                f"{edades_invalidas.sum()}"
                            )

                        else:

                            st.success(
                                "La estructura y los valores del archivo "
                                "superaron las validaciones."
                            )

                            # --------------------------------
                            # Botón para ejecutar predicciones
                            # --------------------------------

                            if st.button(
                                "Calcular predicciones masivas",
                                type="primary",
                                use_container_width=True
                            ):

                                try:

                                    predicciones = modelo.predict(
                                        X_masivo
                                    )

                                    # Conservar todas las columnas
                                    # originales del CSV.

                                    df_resultado = df_masivo.copy()

                                    # Agregar o reemplazar la variable
                                    # objetivo con la predicción.

                                    df_resultado[VARIABLE_OBJETIVO] = (
                                        predicciones
                                    )

                                    # Guardar el resultado en sesión
                                    # para mantenerlo tras una descarga.

                                    st.session_state[
                                        "resultado_masivo"
                                    ] = df_resultado

                                    st.session_state[
                                        "hash_archivo_procesado"
                                    ] = hash_archivo

                                    st.success(
                                        "¡Predicciones calculadas correctamente!"
                                    )

                                except Exception as error:

                                    st.error(
                                        "Ocurrió un error al calcular "
                                        f"las predicciones: {error}"
                                    )

                # --------------------------------------------
                # Mostrar resultados y habilitar descarga
                # --------------------------------------------

                resultado_guardado = st.session_state.get(
                    "resultado_masivo"
                )

                hash_guardado = st.session_state.get(
                    "hash_archivo_procesado"
                )

                if (
                    resultado_guardado is not None
                    and hash_guardado == hash_archivo
                ):

                    st.divider()

                    st.subheader("Resultados de la predicción")

                    col_a, col_b, col_c = st.columns(3)

                    with col_a:

                        st.metric(
                            "Registros procesados",
                            f"{len(resultado_guardado):,}"
                        )

                    with col_b:

                        st.metric(
                            "Puntaje promedio",
                            f"{resultado_guardado[VARIABLE_OBJETIVO].mean():.2f}"
                        )

                    with col_c:

                        st.metric(
                            "Puntaje máximo",
                            f"{resultado_guardado[VARIABLE_OBJETIVO].max():.2f}"
                        )

                    st.write("Vista previa de los resultados:")

                    st.dataframe(
                        resultado_guardado.head(10),
                        use_container_width=True
                    )

                    # ----------------------------------------
                    # Preparar archivo descargable
                    # ----------------------------------------

                    csv_descarga = resultado_guardado.to_csv(
                        index=False,
                        encoding="utf-8-sig"
                    )

                    st.download_button(
                        label="Descargar predicciones CSV",
                        data=csv_descarga,
                        file_name="predicciones_saber_pro.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

        except Exception as error:

            st.error(
                f"No fue posible procesar el archivo: {error}"
            )

# ============================================================
# 11. PIE DE PÁGINA
# ============================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align: center;
        color: #94A3B8;
        font-size: 13px;
        padding: 10px;
    ">
        Aplicación de predicción del puntaje promedio Saber Pro - Modelo con 10% de error (MAPE)
    </div>
    """,
    unsafe_allow_html=True
)
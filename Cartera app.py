import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(
    page_title="Convertidor Excel a Parquet",
    page_icon="📦",
    layout="centered"
)

st.title("📦 Convertidor Excel a Parquet")

st.write(
    "Sube un archivo Excel, conviértelo a Parquet y descarga el archivo generado."
)

archivo = st.file_uploader(
    "Sube tu archivo Excel",
    type=["xlsx", "xls"]
)

def convertir_excel_a_parquet(archivo_subido, barra, estado):
    estado.info("Leyendo archivo Excel...")
    barra.progress(15)

    df = pd.read_excel(archivo_subido)

    total_inicial = len(df)
    filas_eliminadas = 0

    estado.info("Limpiando filas de ZONA DE PRUEBAS...")
    barra.progress(40)

    if "ruta" in df.columns:
        filtro_pruebas = df["ruta"].astype(str).str.contains("ZONA DE PRUEBAS-", na=False)
        filas_eliminadas = filtro_pruebas.sum()
        df = df[~filtro_pruebas]

    estado.info("Ajustando tipos de datos...")
    barra.progress(65)

    if "Localidad" in df.columns:
        df["Localidad"] = df["Localidad"].astype(str)

    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str)

    estado.info("Generando archivo Parquet...")
    barra.progress(85)

    buffer = BytesIO()
    df.to_parquet(buffer, engine="pyarrow", index=False)
    buffer.seek(0)

    barra.progress(100)
    estado.success("Conversión completada correctamente.")

    return df, buffer, total_inicial, filas_eliminadas

if archivo is not None:
    st.success("Archivo cargado correctamente.")

    nombre_salida = archivo.name.rsplit(".", 1)[0] + ".parquet"

    if st.button("Convertir a Parquet"):
        try:
            barra = st.progress(0)
            estado = st.empty()

            df_final, parquet_buffer, total_inicial, filas_eliminadas = convertir_excel_a_parquet(
                archivo,
                barra,
                estado
            )

            st.session_state["parquet_data"] = parquet_buffer.getvalue()
            st.session_state["nombre_salida"] = nombre_salida
            st.session_state["df_preview"] = df_final.head(50)
            st.session_state["total_inicial"] = total_inicial
            st.session_state["filas_eliminadas"] = filas_eliminadas
            st.session_state["filas_finales"] = len(df_final)
            st.session_state["columnas_finales"] = len(df_final.columns)

        except Exception as e:
            st.error(f"Error al convertir el archivo: {e}")

if "parquet_data" in st.session_state:
    st.subheader("Resumen del proceso")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Filas iniciales", f"{st.session_state['total_inicial']:,}")
        st.metric("Filas eliminadas", f"{st.session_state['filas_eliminadas']:,}")

    with col2:
        st.metric("Filas finales", f"{st.session_state['filas_finales']:,}")
        st.metric("Columnas finales", f"{st.session_state['columnas_finales']:,}")

    st.download_button(
        label="⬇️ Descargar archivo Parquet generado",
        data=st.session_state["parquet_data"],
        file_name=st.session_state["nombre_salida"],
        mime="application/octet-stream"
    )

    st.info(
        "El archivo quedó guardado temporalmente en esta sesión. "
        "Mientras no recargues la página, puedes descargarlo cuando quieras."
    )

    st.subheader("Vista previa")
    st.dataframe(st.session_state["df_preview"], use_container_width=True)

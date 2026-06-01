import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(
    page_title="Convertidor Excel a Parquet",
    page_icon="📦",
    layout="centered"
)

st.title("📦 Convertidor Excel a Parquet")
st.write("Sube un archivo Excel y conviértelo a Parquet aplicando las mismas reglas del script original.")

archivo = st.file_uploader(
    "Sube tu archivo Excel",
    type=["xlsx", "xls"]
)

def convertir_excel_a_parquet(archivo_subido):
    df = pd.read_excel(archivo_subido)

    total_inicial = len(df)
    filas_eliminadas = 0

    if "ruta" in df.columns:
        filtro_pruebas = df["ruta"].astype(str).str.contains("ZONA DE PRUEBAS-", na=False)
        filas_eliminadas = filtro_pruebas.sum()
        df = df[~filtro_pruebas]

    if "Localidad" in df.columns:
        df["Localidad"] = df["Localidad"].astype(str)

    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str)

    buffer = BytesIO()
    df.to_parquet(buffer, engine="pyarrow", index=False)
    buffer.seek(0)

    return df, buffer, total_inicial, filas_eliminadas

if archivo is not None:
    st.success("Archivo cargado correctamente.")

    if st.button("Convertir a Parquet"):
        try:
            df_final, parquet_buffer, total_inicial, filas_eliminadas = convertir_excel_a_parquet(archivo)

            st.subheader("Resumen del proceso")
            st.write(f"Filas iniciales: **{total_inicial:,}**")
            st.write(f"Filas eliminadas por ZONA DE PRUEBAS-: **{filas_eliminadas:,}**")
            st.write(f"Filas finales: **{len(df_final):,}**")
            st.write(f"Columnas finales: **{len(df_final.columns):,}**")

            nombre_salida = archivo.name.rsplit(".", 1)[0] + ".parquet"

            st.download_button(
                label="⬇️ Descargar archivo Parquet",
                data=parquet_buffer,
                file_name=nombre_salida,
                mime="application/octet-stream"
            )

            st.subheader("Vista previa")
            st.dataframe(df_final.head(50), use_container_width=True)

        except Exception as e:
            st.error(f"Error al convertir el archivo: {e}")
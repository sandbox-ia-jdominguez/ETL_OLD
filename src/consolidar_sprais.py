#!/usr/bin/env python3
"""
Consolidador de Métricas SprAI

Script que consolida datos de múltiples máquinas agrícolas desde archivos
Excel/CSV en un único CSV consolidado con métricas agregadas.

Uso:
    python consolidar_sprais.py -i archivo.xlsx [--min-ha 8.0]
    python consolidar_sprais.py -i archivo.csv

El script:
1. Lee el archivo Excel (múltiples hojas) o CSV
2. Identifica columnas automáticamente (soporta variantes de nombres)
3. Filtra por hectáreas mínimas
4. Agrega datos por máquina, fecha, lote y cultivo
5. Genera CSV consolidado con métricas

Columnas esperadas:
- Hectáreas en selectivo (variantes: hectareasenselectivo, selectivo)
- Fecha de inicio (variantes: fechadeinicio, fecha)
- Cultivos (hectareas[cultivo])
- Lotes GPS
"""

import argparse
import re
import sys
from pathlib import Path
import pandas as pd


def normalizar(texto):
    """Normaliza texto para búsqueda de columnas (minúsculas, sin acentos)."""
    if not isinstance(texto, str):
        return ""
    texto = texto.lower()
    replacements = (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"))
    for a, b in replacements:
        texto = texto.replace(a, b)
    return re.sub(r'[^a-z0-9]', '', texto)


def leer_y_filtrar(archivo, min_ha):
    """
    Lee archivo Excel/CSV y filtra datos por hectáreas mínimas.

    Args:
        archivo: Ruta del archivo (Excel o CSV)
        min_ha: Hectáreas mínimas para filtrar

    Returns:
        DataFrame consolidado o None si no hay datos
    """
    try:
        if archivo.suffix.lower() == '.csv':
            df_dict = {"Data": pd.read_csv(archivo, sep=None, engine='python')}
        else:
            xls = pd.ExcelFile(archivo)
            df_dict = {name: pd.read_excel(xls, sheet_name=name) for name in xls.sheet_names}
    except Exception as e:
        print(f"✗ Error al leer: {e}")
        sys.exit(1)

    resultados = []
    for sheet_name, df in df_dict.items():
        if df.empty:
            continue

        # Mapeo automático de columnas normalizadas
        col_map = {normalizar(c): c for c in df.columns}

        def buscar(keywords):
            """Busca columna por lista de palabras clave."""
            for k in keywords:
                for nl, no in col_map.items():
                    if k in nl:
                        return no
            return None

        # Identificar columnas clave
        c_sel = buscar(["hectareasenselectivo", "selectivo"])
        c_dia = buscar(["hectareasenmododia", "mododia"])
        c_noche = buscar(["hectareasenmodonoche", "modonoche"])
        c_lote = buscar(["lotesgps", "lote"])
        c_fecha = buscar(["fechadeinicio", "fechainicio", "fecha"])
        c_ahorro = buscar(["ahorroreal", "ahorro"])

        # Columnas por cultivo
        crop_cols = {
            'barbecho': buscar(["hectareasbarbecho"]),
            'soja': buscar(["hectareassoja"]),
            'maiz': buscar(["hectaresmaiz", "hectareasmaiz"]),
            'algodon': buscar(["hectareasalgodon"]),
            'mani': buscar(["hectareasmani"])
        }

        # Validar columnas obligatorias
        if not c_sel or not c_fecha:
            continue

        def get_crop(row):
            """Determina el cultivo dominante por hectáreas."""
            for name, col in crop_cols.items():
                if col and row[col] > 0:
                    return name
            return "N/D"

        # Procesar datos
        df["total_ha"] = df[c_sel].fillna(0)
        df_filtrado = df[df["total_ha"] >= min_ha].copy()
        if df_filtrado.empty:
            continue

        def limpiar_lote(l):
            """Extrae identificador de lote."""
            m = re.match(r"([A-Za-z0-9\-]+)", str(l))
            return m.group(1) if m else str(l)

        # Columnas de salida
        df_filtrado["Maquina_Final"] = sheet_name
        df_filtrado["Lote_Final"] = df_filtrado[c_lote].apply(limpiar_lote) if c_lote else "N/D"
        df_filtrado["Fecha_Final"] = pd.to_datetime(df_filtrado[c_fecha]).dt.date
        df_filtrado["Cultivo"] = df_filtrado.apply(get_crop, axis=1)
        df_filtrado["Ha_Dia"] = df_filtrado[c_dia].fillna(0) if c_dia else 0
        df_filtrado["Ha_Noche"] = df_filtrado[c_noche].fillna(0) if c_noche else 0
        df_filtrado["Ahorro_Val"] = pd.to_numeric(df_filtrado[c_ahorro], errors='coerce').fillna(0)

        resultados.append(df_filtrado)

    return pd.concat(resultados, ignore_index=True) if resultados else None


def main():
    """Función principal - punto de entrada del script."""
    parser = argparse.ArgumentParser(
        description='Consolidador de métricas SprAI'
    )
    parser.add_argument("-i", "--input", required=True, help="Archivo Excel/CSV de entrada")
    parser.add_argument("--min-ha", type=float, default=8.0, help="Hectáreas mínimas (default: 8.0)")
    args = parser.parse_args()

    archivo = Path(args.input)
    if not archivo.exists():
        print(f"✗ Archivo no encontrado: {archivo}")
        sys.exit(1)

    salida = archivo.with_name(f"{archivo.stem}_consolidado.csv")

    print(f"📂 Procesando: {archivo}")
    df = leer_y_filtrar(archivo, args.min_ha)

    if df is not None:
        # Agregar datos por máquina, fecha, lote y cultivo
        agg = df.groupby(["Maquina_Final", "Fecha_Final", "Lote_Final", "Cultivo"]).agg(
            Sesiones=("total_ha", "count"),
            Ha_Totales=("total_ha", "sum"),
            Ha_Dia=("Ha_Dia", "sum"),
            Ha_Noche=("Ha_Noche", "sum"),
            Ahorro_Promedio=("Ahorro_Val", "mean")
        ).reset_index()

        agg.to_csv(salida, index=False, sep=';', encoding='utf-8-sig')
        print(f"✅ Consolidado generado: {salida}")
        print(f"   - {len(agg)} registros agregados")
        print(f"   - Total hectáreas: {agg['Ha_Totales'].sum():.2f}")
    else:
        print("✗ No se encontraron datos.")
        sys.exit(1)


if __name__ == "__main__":
    main()

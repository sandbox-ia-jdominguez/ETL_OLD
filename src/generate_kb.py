"""
Generador de Knowledge Bases SprAI

Script que genera dos JSONs optimizados para análisis:
1. agent_knowledge_base.json - Métricas y análisis para agentes IA
2. fleet_knowledge_base.json - Información de la flota de máquinas

Usa archivos CSV consolidados como entrada y genera JSONs estructurados
para consultas rápidas sin procesar datos crudos repetidamente.

Variables de entorno:
- SPRAI_DATA_DIR: Directorio con datos consolidados
- SPRAI_DEV_DIR: Directorio del proyecto (salida de JSONs)
"""

import pandas as pd
import json
import os
from datetime import datetime


# --- CONFIGURACIÓN DE RUTAS ---
# Permitir override por variables de entorno
DATA_DIR = os.getenv('SPRAI_DATA_DIR', '/home/jfdominguez/IA_share/Sprai')
DEV_DIR = os.getenv('SPRAI_DEV_DIR', '/home/jfdominguez/IA_share/sprai-processor')

PATH_METRICS = os.path.join(DATA_DIR, "SprAIs metrics database_consolidado.csv")
PATH_FLEET = os.path.join(DATA_DIR, "Todas las maquinas.csv")

KB_AMAGGI = os.path.join(DEV_DIR, "agent_knowledge_base.json")
KB_FLEET = os.path.join(DEV_DIR, "fleet_knowledge_base.json")


def aplanar(datos):
    """
    Limpia claves complejas para que el JSON sea válido.
    Convierte claves complejas a strings.
    """
    if isinstance(datos, dict):
        return {str(k): aplanar(v) for k, v in datos.items()}
    return datos


def process_fleet():
    """
    Procesa datos de flota y genera fleet_knowledge_base.json.

    Extrae:
    - Resumen global de hectáreas y máquinas activas
    - Rankings top 10 por diferentes métricas
    - Máquinas con actividad reciente
    """
    if not os.path.exists(PATH_FLEET):
        print(f"⚠️  No se encontró: {PATH_FLEET}")
        return

    df = pd.read_csv(PATH_FLEET, skiprows=1)
    cols = df.columns
    df_clean = df[df.iloc[:, 0] != 'TODOS LOS SPRAI'].copy()
    total_row = df[df.iloc[:, 0] == 'TODOS LOS SPRAI']

    def get_top(col_idx, n=10):
        """Obtiene top N registros de una columna."""
        return df_clean.nlargest(n, cols[col_idx])[[cols[0], cols[col_idx]]].to_dict(orient='records')

    fleet_kb = {
        "1_resumen_global_historico_hectareas": {
            "total_hectareas_selectivo": round(float(total_row.iloc[0, 2]), 2),
            "total_hectareas_barbecho": round(float(total_row.iloc[0, 3]), 2),
            "total_hectareas_soja": round(float(total_row.iloc[0, 4]), 2),
            "cantidad_maquinas_activas": len(df_clean)
        },
        "2_vistas_inteligentes_rankings_top10": {
            "top10_historico_hectareas_selectivo": get_top(2),
            "top10_historico_hectareas_barbecho": get_top(3),
            "lideres_campana_actual_25_26_hectareas_selectivo": get_top(30),
            "lideres_campana_anterior_24_25_hectareas_selectivo": get_top(22),
            "ranking_uso_nocturno_historico_hectareas": get_top(9),
            "especialistas_historicos_soja": get_top(4),
            "especialistas_historicos_algodon": get_top(6)
        },
        "3_estado_de_la_red": {
            "maquinas_con_actividad_2026": df_clean[df_clean[cols[1]].str.contains('2026', na=False)][cols[0]].tolist()
        }
    }

    with open(KB_FLEET, 'w', encoding='utf-8') as f:
        json.dump(aplanar(fleet_kb), f, indent=4, ensure_ascii=False)
    print("✅ fleet_knowledge_base.json generado.")


def process_amaggi():
    """
    Procesa métricas consolidadas y genera agent_knowledge_base.json.

    Genera análisis por:
    - Gestión operativa (KPIs)
    - Temporal (mensual, semanal, diario)
    - Geográfico (por lote)
    - Agronómico (por cultivo)
    - Eficiencia horaria
    """
    if not os.path.exists(PATH_METRICS):
        print(f"⚠️  No se encontró: {PATH_METRICS}")
        return

    df = pd.read_csv(PATH_METRICS, sep=';')
    df['Fecha_Final'] = pd.to_datetime(df['Fecha_Final'])
    df['Año'] = df['Fecha_Final'].dt.year
    df['Mes'] = df['Fecha_Final'].dt.to_period('M').astype(str)
    df['Semana'] = df['Fecha_Final'].dt.isocalendar().week
    df['Dia_Semana'] = df['Fecha_Final'].dt.day_name()

    daily_has = df.groupby('Fecha_Final')['Ha_Totales'].sum()

    # --- SECTION 1: KPIs Operativos ---
    kpis = {
        "total_hectareas_selectivas": round(float(df['Ha_Totales'].sum()), 2),
        "ahorro_medio_global_porcentaje": round(float(df['Ahorro_Promedio'].mean()), 2),
        "record_24h_hectareas": {
            "valor_maximo_has": round(float(daily_has.max()), 2),
            "fecha_record": str(daily_has.idxmax().date())
        },
        "balance_diurno_nocturno_hectareas": {
            "diurno_has": round(float(df['Ha_Dia'].sum()), 2),
            "nocturno_has": round(float(df['Ha_Noche'].sum()), 2)
        }
    }

    # --- SECTION 2: Análisis Temporal ---
    temporal = {
        "mensual_por_cultivo_has_y_ahorro": df.groupby(['Mes', 'Cultivo']).agg({'Ha_Totales': 'sum', 'Ahorro_Promedio': 'mean'}).round(2).to_dict('index'),
        "semanal_hectareas_totales": df.groupby(['Año', 'Semana'])['Ha_Totales'].sum().round(2).to_dict(),
        "dia_de_la_semana_promedios_has_y_ahorro": df.groupby('Dia_Semana').agg({'Ha_Totales': 'mean', 'Ahorro_Promedio': 'mean'}).round(2).to_dict('index')
    }

    # --- SECTION 3: Análisis Geográfico ---
    geografico = {
        lote: {
            "hectareas_totales": round(float(g['Ha_Totales'].sum()), 2),
            "ahorro_promedio_porcentaje": round(float(g['Ahorro_Promedio'].mean()), 2),
            "cultivo_dominante": str(g['Cultivo'].mode()[0]) if not g['Cultivo'].mode().empty else "N/D"
        } for lote, g in df.groupby('Lote_Final')
    }

    # --- SECTION 4: Análisis Agronómico ---
    agronomico = {
        "hectareas_por_ano": df.groupby('Año')['Ha_Totales'].sum().round(2).to_dict(),
        "hectareas_por_cultivo_mix": df.groupby('Cultivo')['Ha_Totales'].sum().round(2).to_dict(),
        "ahorro_por_cultivo_eficiencia": df.groupby('Cultivo')['Ahorro_Promedio'].mean().round(2).to_dict()
    }

    # --- SECTION 5: Análisis de Eficiencia ---
    eficiencia = {
        "hectareas_dia_vs_noche_por_cultivo": df.groupby('Cultivo').agg({'Ha_Dia': 'sum', 'Ha_Noche': 'sum'}).round(2).to_dict('index')
    }

    # Construcción de KB final
    agent_kb = {
        "1_gestion_operativa_kpis": kpis,
        "2_analisis_temporal_hectareas": temporal,
        "3_analisis_geografico_nivel_lote": geografico,
        "4_analisis_agronomico_hectareas": agronomico,
        "5_analisis_eficiencia_matriz_horaria": eficiencia
    }

    with open(KB_AMAGGI, 'w', encoding='utf-8') as f:
        json.dump(aplanar(agent_kb), f, indent=4, ensure_ascii=False)
    print("✅ agent_knowledge_base.json generado.")


if __name__ == "__main__":
    print(f"📍 DATA_DIR: {DATA_DIR}")
    print(f"📍 DEV_DIR: {DEV_DIR}")
    process_fleet()
    process_amaggi()

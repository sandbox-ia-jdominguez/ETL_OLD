"""
Servidor MCP (Model Context Protocol) SprAI

Expone las knowledge bases y datos como herramientas consultables para
integración con Claude y otros LLMs.

Herramientas disponibles:
- get_summary_metrics(): Obtiene resumen optimizado de métricas
- query_csv_fallback(): Acceso directo al CSV consolidado (fallback)

Uso:
    python mcp_server.py

El servidor se inicia en modo stdio y se puede integrar con Claude.

Variables de entorno:
- SPRAI_PROJECT_DIR: Directorio del proyecto
- SPRAI_DATA_DIR: Directorio con datos
"""

import os
import json
import pandas as pd
from datetime import datetime
from mcp.server.fastmcp import FastMCP


# --- CONFIGURACIÓN DE RUTAS ---
PROJECT_DIR = os.getenv('SPRAI_DEV_DIR', '/home/jfdominguez/IA_share/sprai-processor')
DATA_DIR = os.getenv('SPRAI_DATA_DIR', '/home/jfdominguez/IA_share/Sprai')

KB_PATH = os.path.join(PROJECT_DIR, "agent_knowledge_base.json")
CSV_PATH = os.path.join(DATA_DIR, "SprAIs metrics database_consolidado.csv")
LOG_PATH = os.path.join(PROJECT_DIR, "csv_fallback_log.txt")

# Inicializar Servidor MCP
mcp = FastMCP("SpraiMetrics")


@mcp.tool()
def get_summary_metrics() -> str:
    """
    Consulta el resumen optimizado de métricas (Knowledge Base).

    Usa esto como fuente principal de información. Contiene:
    - KPIs operativos (total hectáreas, ahorros, records)
    - Análisis temporal (mensual, semanal, diario)
    - Análisis geográfico (por lote)
    - Análisis agronómico (por cultivo)
    - Análisis de eficiencia (diurno/nocturno)

    Returns:
        JSON con todo el análisis estructurado
    """
    if not os.path.exists(KB_PATH):
        return "Error: El archivo Knowledge Base no ha sido generado. Ejecuta generate_kb.py primero."

    try:
        with open(KB_PATH, 'r', encoding='utf-8') as f:
            return json.dumps(json.load(f), indent=2, ensure_ascii=False)
    except Exception as e:
        return f"Error al leer KB: {str(e)}"


@mcp.tool()
def query_csv_fallback(reason: str, query_filter: str) -> str:
    """
    Acceso directo al CSV consolidado (fallback).

    SOLO usa esto si el dato específico no está en get_summary_metrics().
    Requiere una razón para el log.

    Args:
        reason: Razón por la que se necesita acceso al CSV
        query_filter: Filtro o descripción de lo que se busca

    Returns:
        Muestra de datos del CSV
    """
    try:
        # 1. Registrar el acceso en el log
        timestamp = datetime.now().isoformat()
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] - FALLBACK - Razón: {reason} - Query: {query_filter}\n")

        # 2. Leer el CSV
        df = pd.read_csv(CSV_PATH, sep=';')

        # Devolver últimas 5 filas como muestra
        return f"Acceso registrado. Mostrando muestra de datos:\n{df.tail(5).to_csv(index=False)}"

    except Exception as e:
        return f"Error al acceder al CSV: {str(e)}"


if __name__ == "__main__":
    print(f"📍 Iniciando servidor MCP")
    print(f"📍 KB_PATH: {KB_PATH}")
    print(f"📍 CSV_PATH: {CSV_PATH}")
    mcp.run()

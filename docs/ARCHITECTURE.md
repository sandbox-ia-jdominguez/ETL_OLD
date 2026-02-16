# Arquitectura del Sistema - SprAI Processor

## Visión General

SprAI Processor es un pipeline de procesamiento de datos diseñado para:
1. Consolidar métricas de múltiples máquinas agrícolas
2. Generar análisis estructurados (knowledge bases)
3. Exponer datos vía API (servidor MCP)

```
┌─────────────────────────────────────────────────────────────────┐
│                     SprAI Processor Pipeline                     │
└─────────────────────────────────────────────────────────────────┘

INPUT (Excel/CSV Raw)
        │
        ├─→ [consolidar_sprais.py]
        │   ├─ Normalizar columnas
        │   ├─ Filtrar por hectáreas
        │   └─ Agregar datos
        │
        ├─→ OUTPUT: metricas_consolidado.csv
        │
        ├─→ [generate_kb.py]
        │   ├─ Analizar temporal
        │   ├─ Analizar geográfico
        │   ├─ Analizar agronómico
        │   └─ Analizar eficiencia
        │
        ├─→ OUTPUT: agent_knowledge_base.json
        ├─→ OUTPUT: fleet_knowledge_base.json
        │
        ├─→ [mcp_server.py]
        │   ├─ Exponer get_summary_metrics()
        │   └─ Exponer query_csv_fallback()
        │
        └─→ OUTPUT: APIs para Claude/LLMs
```

## Componentes Principales

### 1. consolidar_sprais.py

**Propósito:** Convertir datos crudos en formato estándar consolidado.

**Entrada:**
- Excel con múltiples hojas (una por máquina) o CSV
- Columnas con nombres variados (normaliza automáticamente)

**Proceso:**
```python
1. Leer archivo (Excel/CSV)
2. Para cada hoja:
   a. Normalizar nombres de columnas
   b. Buscar columnas clave (hectáreas, fecha, cultivos, etc.)
   c. Filtrar por hectáreas mínimas
   d. Extractar cultivo dominante
   e. Crear columnas estándar
3. Agregar por (máquina, fecha, lote, cultivo)
4. Generar CSV consolidado con columnas:
   - Maquina_Final: Identificador de máquina
   - Fecha_Final: Fecha de la sesión
   - Lote_Final: Identificador de lote
   - Cultivo: Tipo de cultivo
   - Sesiones: Cantidad de sesiones agregadas
   - Ha_Totales: Total de hectáreas
   - Ha_Dia / Ha_Noche: Desglose horario
   - Ahorro_Promedio: Ahorro promedio en porcentaje
```

**Salida:**
- CSV consolidado con estructura estándar
- Ejemplo: `metricas_consolidado.csv`

**Ventajas:**
- Automatiza búsqueda de columnas (tolera variantes)
- Normaliza nombres de máquinas y lotes
- Agrega a nivel granular para análisis

### 2. generate_kb.py

**Propósito:** Crear JSONs pre-procesados para consultas rápidas sin reprocessamiento.

**Entrada:**
- CSV consolidado de métricas
- CSV de flota de máquinas

**Proceso:**

#### Sección 1: Gestión Operativa (KPIs)
```json
{
  "total_hectareas_selectivas": 15234.50,
  "ahorro_medio_global_porcentaje": 23.45,
  "record_24h_hectareas": {
    "valor_maximo_has": 245.30,
    "fecha_record": "2026-02-15"
  }
}
```

#### Sección 2: Análisis Temporal
```json
{
  "mensual_por_cultivo": {...},    // Ha y ahorro por mes y cultivo
  "semanal_hectareas": {...},      // Ha por semana
  "dia_semana_promedios": {...}    // Promedios por día de la semana
}
```

#### Sección 3: Análisis Geográfico
```json
{
  "Lote_A": {
    "hectareas_totales": 542.30,
    "ahorro_promedio": 22.5,
    "cultivo_dominante": "soja"
  }
}
```

#### Sección 4: Análisis Agronómico
```json
{
  "hectareas_por_ano": {...},      // Ha por año
  "hectareas_por_cultivo": {...},  // Ha por cultivo
  "ahorro_por_cultivo": {...}      // Eficiencia por cultivo
}
```

#### Sección 5: Análisis de Eficiencia
```json
{
  "hectareas_dia_vs_noche_por_cultivo": {...}  // Desglose horario
}
```

**Salida:**
- `agent_knowledge_base.json` - Para agentes IA
- `fleet_knowledge_base.json` - Para análisis de flota

**Ventajas:**
- Precalcula análisis complejos
- Comprime datos (~95% reduction)
- Consultas instantáneas sin reprocessamiento
- Permite integración con LLMs

### 3. mcp_server.py

**Propósito:** Exponer KBs como herramientas consultables vía protocolo MCP.

**Protocolo:** Model Context Protocol (Claude compatible)

**Herramientas Expuestas:**

#### Herramienta 1: `get_summary_metrics()`
```
Input: Ninguno
Output: JSON con todas las KBs

Casos de uso:
- Obtener resumen de métricas
- Análisis temporal
- Rankings y estadísticas
- Información de flota
```

#### Herramienta 2: `query_csv_fallback(reason, query_filter)`
```
Input:
  - reason: Razón para el fallback (para logging)
  - query_filter: Descripción de lo que se busca

Output: Muestra de datos del CSV consolidado

Casos de uso:
- Acceder a datos específicos no en KBs
- Análisis granulares
- Logging de consultas

Nota: Úsalo SOLO si el dato no está en get_summary_metrics()
```

**Logging:**
- Todas las llamadas a fallback se registran en `csv_fallback_log.txt`
- Permite auditoría de qué datos se consultan y por qué

**Integración:**
```json
// En configuración de Claude Desktop
{
  "mcpServers": {
    "sprai": {
      "command": "python",
      "args": ["/path/to/src/mcp_server.py"]
    }
  }
}
```

## Flujo de Datos Completo

```
┌─────────────────────┐
│   Excel/CSV Raw     │  ← Input del usuario
│  (múltiples hojas)  │
└──────────┬──────────┘
           │
      [consolidar_sprais.py]
      Normaliza + Filtra + Agrega
           │
           ├─→ Metricas_consolidado.csv (estándar)
           │
      [generate_kb.py]
      Análisis temporal, geográfico, agronómico, eficiencia
           │
           ├─→ agent_knowledge_base.json
           ├─→ fleet_knowledge_base.json
           │
      [mcp_server.py]
      Expone como API
           │
           ├─→ get_summary_metrics()
           ├─→ query_csv_fallback()
           │
      Claude / LLMs
      Consultan vía MCP
           │
           └─→ Análisis, reportes, insights
```

## Separación de Responsabilidades

| Componente | Responsabilidad | Input | Output |
|-----------|-----------------|-------|--------|
| consolidar_sprais.py | Normalizar datos crudos | Excel/CSV | CSV estándar |
| generate_kb.py | Pre-procesar análisis | CSV consolidado | JSONs de análisis |
| mcp_server.py | Exponer APIs | JSONs | Herramientas MCP |

## Ventajas del Diseño

✅ **Separación clara:** Cada componente hace una cosa bien
✅ **Composable:** Pueden usarse independientemente
✅ **Escalable:** Fácil agregar nuevos análisis
✅ **Auditable:** Logging de accesos fallback
✅ **Flexible:** Soporta variantes de entrada
✅ **Eficiente:** Pre-cálculos evitan reprocessamiento

## Extensibilidad

Puedes agregar nuevos análisis sin cambiar el pipeline:

```python
# En generate_kb.py, agregar nuevas secciones:

nuevo_analisis = {
    "6_mi_analisis_personalizado": {
        # tu lógica aquí
    }
}

agent_kb.update(nuevo_analisis)
```

O nuevas herramientas en mcp_server.py:

```python
@mcp.tool()
def mi_herramienta_nueva():
    """Mi nueva herramienta."""
    return "resultado"
```

## Consideraciones de Rendimiento

| Operación | Tiempo Típico | Datos |
|----------|---------------|-------|
| Consolidar 1000 registros | ~2s | ~50MB Excel |
| Generar KBs | ~1s | CSV consolidado |
| Consulta KB | ~0ms | Instant (JSON precalculado) |
| Fallback CSV | ~100ms | Dataset completo |

## Diagrama de Dependencias

```
consolidar_sprais.py
  ├─ pandas (lectura/procesamiento)
  └─ pathlib (manejo de rutas)

generate_kb.py
  ├─ pandas (análisis)
  ├─ json (serialización)
  └─ os (rutas)

mcp_server.py
  ├─ pandas (query_csv_fallback)
  ├─ json (get_summary_metrics)
  ├─ mcp.server.fastmcp (exposición de herramientas)
  └─ os (rutas)
```

Para más detalles específicos, revisa:
- **[DATA_SCHEMA.md](DATA_SCHEMA.md)** - Estructura de datos
- **[USAGE.md](USAGE.md)** - Cómo usar cada componente
- **[MCP_SERVER.md](MCP_SERVER.md)** - Detalles del servidor

# Servidor MCP - SprAI Processor

## ¿Qué es MCP?

**MCP** (Model Context Protocol) es un protocolo abierto que permite a LLMs como Claude acceder a herramientas y datos estructurados.

SprAI Processor expone dos herramientas principales vía MCP:
1. `get_summary_metrics()` - Resumen pre-procesado de análisis
2. `query_csv_fallback()` - Acceso directo a datos crudos (fallback)

## Iniciando el Servidor

### Opción 1: Línea de Comandos Simple

```bash
python src/mcp_server.py
```

El servidor se inicia en modo stdio (entrada/salida estándar).

### Opción 2: Con Integración Claude Desktop

Edita `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sprai-processor": {
      "command": "python",
      "args": ["/home/jfdominguez/IA_share/sprai-processor/src/mcp_server.py"],
      "env": {
        "SPRAI_DATA_DIR": "/home/jfdominguez/IA_share/Sprai",
        "SPRAI_DEV_DIR": "/home/jfdominguez/IA_share/sprai-processor"
      }
    }
  }
}
```

Luego reinicia Claude Desktop. Las herramientas estarán disponibles.

### Opción 3: Con Variables de Entorno

```bash
export SPRAI_DATA_DIR="/datos/produccion"
export SPRAI_DEV_DIR="/proyectos/sprai-processor"
python src/mcp_server.py
```

## Herramientas Disponibles

### Herramienta 1: get_summary_metrics()

**Propósito:** Obtener resumen completo de análisis pre-procesados.

**Parámetros:** Ninguno

**Retorna:** JSON con todas las knowledge bases

**Ejemplo de Uso (en Claude):**

```
Usuario: ¿Cuál es el total de hectáreas procesadas?

Claude: Voy a consultar las métricas...

[Usa herramienta: get_summary_metrics()]

Respuesta: El total de hectáreas selectivas procesadas es de 15,234.50 hectáreas,
con un ahorro promedio global del 23.45%.
```

**Estructura de Respuesta:**

```json
{
  "1_gestion_operativa_kpis": {
    "total_hectareas_selectivas": 15234.50,
    "ahorro_medio_global_porcentaje": 23.45,
    "record_24h_hectareas": {...}
  },
  "2_analisis_temporal_hectareas": {...},
  "3_analisis_geografico_nivel_lote": {...},
  "4_analisis_agronomico_hectareas": {...},
  "5_analisis_eficiencia_matriz_horaria": {...},
  "1_resumen_global_historico_hectareas": {...},
  "2_vistas_inteligentes_rankings_top10": {...},
  "3_estado_de_la_red": {...}
}
```

**Cuándo Usar:**
- Necesitas estadísticas generales
- Quieres análisis agregados
- Buscas rankings o comparativas
- ✅ ÚSALO PRIMERO siempre

### Herramienta 2: query_csv_fallback(reason, query_filter)

**Propósito:** Acceso directo al CSV consolidado cuando necesitas datos muy específicos.

**Parámetros:**
- `reason` (string, obligatorio): Razón para acceder al CSV (para auditoría)
- `query_filter` (string, obligatorio): Descripción de lo que buscas

**Retorna:** Muestra de filas del CSV consolidado

**Ejemplo de Uso (en Claude):**

```
Usuario: ¿Qué sesiones tuvo SPRAI-001 en febrero?

Claude: Necesito acceder a datos específicos...

[Usa herramienta: query_csv_fallback(
  reason="Buscar sesiones específicas de máquina en período",
  query_filter="Máquina SPRAI-001, período febrero 2026"
)]

Respuesta: SPRAI-001 procesó 23 sesiones en febrero...
```

**Output:**

```csv
Maquina_Final;Fecha_Final;Lote_Final;Cultivo;Sesiones;Ha_Totales;Ha_Dia;Ha_Noche;Ahorro_Promedio
SPRAI-001;2026-02-01;Lote-A;soja;1;24.50;12.30;12.20;23.50
SPRAI-001;2026-02-05;Lote-B;maiz;1;18.20;10.10;8.10;24.10
...
```

**Cuándo Usar:**
- El dato NO está en get_summary_metrics()
- Necesitas acceso a filas específicas
- Buscas análisis muy granulares
- ❌ NO USES como primera opción (menos eficiente)

**Logging:**

Todas las llamadas se registran en `csv_fallback_log.txt`:

```
[2026-02-16T14:30:45.123456] - FALLBACK - Razón: Búsqueda específica de máquina - Query: SPRAI-001 febrero
[2026-02-16T14:31:12.456789] - FALLBACK - Razón: Análisis de cultivos raros - Query: Algodón 2026
```

## Ejemplos de Uso

### Ejemplo 1: Consulta Simple de KPIs

**Pregunta:** "¿Cuál fue el record de hectáreas en 24h?"

**Proceso:**
1. Claude llama `get_summary_metrics()`
2. Lee `1_gestion_operativa_kpis.record_24h_hectareas`
3. Responde: "El record fue de 245.30 ha el 2026-02-15"

### Ejemplo 2: Análisis Temporal

**Pregunta:** "¿Cuál fue el cultivo más procesado en enero?"

**Proceso:**
1. Claude llama `get_summary_metrics()`
2. Lee `4_analisis_agronomico_hectareas.hectareas_por_cultivo_mix`
3. Filtra por mes = "2026-01" en `2_analisis_temporal_hectareas`
4. Responde con cultivo dominante

### Ejemplo 3: Búsqueda Específica Requiriendo Fallback

**Pregunta:** "¿SPRAI-001 procesó más en modo día o noche?"

**Proceso:**
1. Claude intenta con `get_summary_metrics()`
2. Los datos están pero son globales, no por máquina
3. Llama `query_csv_fallback("Análisis diurno/nocturno por máquina", "SPRAI-001")`
4. Suma Ha_Dia vs Ha_Noche para esa máquina
5. Responde comparativa

### Ejemplo 4: Ranking de Máquinas

**Pregunta:** "¿Cuáles son las 5 máquinas con más hectáreas?"

**Proceso:**
1. Claude llama `get_summary_metrics()`
2. Lee `2_vistas_inteligentes_rankings_top10.top10_historico_hectareas_selectivo`
3. Toma los primeros 5
4. Responde ranking completo

## Configuración

### Variables de Entorno

```bash
# Rutas de datos
export SPRAI_DATA_DIR="/ruta/a/datos"      # Default: /home/jfdominguez/IA_share/Sprai
export SPRAI_DEV_DIR="/ruta/a/proyecto"    # Default: /home/jfdominguez/IA_share/sprai-processor

# Otros (opcionales)
export MCP_LOG_LEVEL="DEBUG"                # Para logs más verbosos
```

### Archivos de Configuración

El servidor espera estos archivos:

```
$SPRAI_DEV_DIR/
  ├── agent_knowledge_base.json       ← Generado por generate_kb.py
  └── csv_fallback_log.txt            ← Creado automáticamente

$SPRAI_DATA_DIR/
  ├── SprAIs metrics database_consolidado.csv    ← Input para generación
  └── Todas las maquinas.csv                      ← Input para generación
```

## Troubleshooting

### Error: "El archivo Knowledge Base no ha sido generado"

**Causa:** No se ha ejecutado `generate_kb.py`

**Solución:**
```bash
python src/generate_kb.py
```

### Error: "No such file or directory"

**Causa:** Rutas incorrectas en variables de entorno

**Solución:**
```bash
# Verifica las rutas
echo $SPRAI_DATA_DIR
echo $SPRAI_DEV_DIR

# Y configúralas correctamente
export SPRAI_DATA_DIR="/ruta/correcta"
export SPRAI_DEV_DIR="/otra/ruta"
```

### El servidor inicia pero Claude no ve herramientas

**Causa:** La configuración de Claude Desktop no es correcta

**Solución:**
1. Verifica `~/.config/Claude/claude_desktop_config.json`
2. Reinicia Claude Desktop completamente
3. Verifica que la ruta es absoluta y existe

```json
{
  "mcpServers": {
    "sprai": {
      "command": "python",
      "args": ["/full/absolute/path/to/mcp_server.py"]
    }
  }
}
```

### Las llamadas a fallback son muy lentas

**Causa:** El CSV es muy grande y está siendo leído completamente

**Solución:**
- Usa `get_summary_metrics()` siempre que sea posible
- Fallback es para casos excepcionales
- Considera limitar datos a períodos más pequeños

## Performance

| Operación | Tiempo | Tamaño |
|----------|--------|--------|
| get_summary_metrics() | ~0ms | ~50KB JSON |
| query_csv_fallback() | ~100ms | CSV completo |

Recomendación: Usa siempre `get_summary_metrics()` primero.

## Seguridad

⚠️ **Nota de Seguridad:**

El servidor MCP:
- ✅ Expone solo datos pre-procesados (KB)
- ✅ Registra accesos al CSV (auditoría)
- ✅ Lee archivos, no modifica
- ⚠️ No tiene autenticación (solo para uso local)

Para producción en red:
- Implementa autenticación
- Usa HTTPS/TLS
- Limita acceso por IP
- Registra todos los accesos

## Integración Avanzada

### Llamadas Programáticas

```python
# Si necesitas acceder desde Python directamente:
import json

# Leer KB manualmente
with open('agent_knowledge_base.json') as f:
    kb = json.load(f)

print(kb['1_gestion_operativa_kpis']['total_hectareas_selectivas'])
```

### Custom Tools

Puedes agregar nuevas herramientas en `mcp_server.py`:

```python
@mcp.tool()
def mi_herramienta_personalizada(parametro: str) -> str:
    """Mi nueva herramienta."""
    # Tu lógica aquí
    return "resultado"
```

## Monitoreo

### Ver Logs de Fallback

```bash
# Últimas 10 llamadas
tail -10 csv_fallback_log.txt

# Buscar patrón
grep "SPRAI-001" csv_fallback_log.txt
```

### Estadísticas de Uso

```bash
# Cantidad de accesos fallback
wc -l csv_fallback_log.txt

# Tipos de razones más comunes
cut -d' ' -f7 csv_fallback_log.txt | sort | uniq -c | sort -rn
```

## Próximos Pasos

Después de configurar el servidor:
1. Verifica que Claude puede acceder a herramientas
2. Prueba con consultas simples
3. Lee [ARCHITECTURE.md](ARCHITECTURE.md) para comprender el flujo
4. Revisa [USAGE.md](USAGE.md) para casos de uso avanzados

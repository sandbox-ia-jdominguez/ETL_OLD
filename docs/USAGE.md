# Guía de Uso - SprAI Processor

## Uso Básico

### Consolidar Archivos Excel/CSV

El paso más importante: convertir datos crudos en un CSV consolidado.

```bash
# Uso básico
python src/consolidar_sprais.py -i archivo.xlsx

# Con filtro de hectáreas mínimas (default: 8.0)
python src/consolidar_sprais.py -i archivo.xlsx --min-ha 10.0

# Con CSV como entrada
python src/consolidar_sprais.py -i datos.csv
```

**¿Qué hace?**
1. Lee el Excel (soporta múltiples hojas) o CSV
2. Identifica columnas automáticamente
3. Filtra por hectáreas mínimas
4. Agrega datos por máquina, fecha, lote y cultivo
5. Genera `archivo_consolidado.csv`

**Ejemplo:**
```bash
python src/consolidar_sprais.py -i datos/metricas_febrero.xlsx --min-ha 8.0
# Genera: datos/metricas_febrero_consolidado.csv
```

**Output:**
```
✅ Consolidado generado: datos/metricas_febrero_consolidado.csv
   - 245 registros agregados
   - Total hectáreas: 1842.50
```

### Generar Knowledge Bases

Las KBs son JSONs optimizados que contienen análisis pre-procesados.

```bash
# Asegúrate de que los archivos consolidados existan en la ruta de datos
python src/generate_kb.py
```

**¿Qué hace?**
1. Lee métricas consolidadas (SprAIs metrics database_consolidado.csv)
2. Lee información de flota (Todas las maquinas.csv)
3. Genera `agent_knowledge_base.json` - Análisis de métricas
4. Genera `fleet_knowledge_base.json` - Información de flota

**Estructura de KB generada:**

```json
{
  "1_gestion_operativa_kpis": {
    "total_hectareas_selectivas": 15234.50,
    "ahorro_medio_global_porcentaje": 23.45
  },
  "2_analisis_temporal_hectareas": {
    "mensual_por_cultivo": {...},
    "semanal_hectareas_totales": {...}
  },
  ...
}
```

### Ejecutar Servidor MCP

Expone las KBs como herramientas consultables para Claude.

```bash
python src/mcp_server.py
```

**¿Qué hace?**
- Inicia servidor en modo stdio
- Expone `get_summary_metrics()` - Obtiene resumen de métricas
- Expone `query_csv_fallback()` - Acceso directo al CSV

El servidor se integra con Claude o se puede usar vía stdin/stdout.

## Casos de Uso Comunes

### Caso 1: Procesar un nuevo archivo de métricas

```bash
# 1. Consolidar el archivo
python src/consolidar_sprais.py -i datos/febrero_2026.xlsx --min-ha 8.0

# 2. Copiar el consolidado a la carpeta de datos
cp datos/febrero_2026_consolidado.csv ~/IA_share/Sprai/SprAIs\ metrics\ database_consolidado.csv

# 3. Regenerar KBs
python src/generate_kb.py

# 4. (Opcional) Reiniciar servidor MCP
# python src/mcp_server.py
```

### Caso 2: Filtrar por hectáreas mínimas diferentes

```bash
# Consolidar con 10 hectáreas mínimas
python src/consolidar_sprais.py -i datos/metricas.xlsx --min-ha 10.0

# Consolidar con 5 hectáreas mínimas (menos restrictivo)
python src/consolidar_sprais.py -i datos/metricas.xlsx --min-ha 5.0
```

### Caso 3: Analizar datos de ejemplo

```bash
# Los datos de ejemplo están en examples/data/
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx

# Configura variables de entorno para apuntar a ejemplos
export SPRAI_DATA_DIR="$(pwd)/examples/data"
export SPRAI_DEV_DIR="$(pwd)"

# Genera KBs con los datos de ejemplo
python src/generate_kb.py
```

### Caso 4: Pipeline completo automático

```bash
# Ejecuta el script de actualización que hace todo:
./scripts/update.sh
```

Este script:
1. Valida el entorno
2. Consolida si hay archivos nuevos
3. Genera KBs
4. Crea reportes

## Integración con Claude

### Opción 1: Usar con Claude Desktop App

```json
// En ~/.config/Claude/claude_desktop_config.json
{
  "mcpServers": {
    "sprai-processor": {
      "command": "python",
      "args": ["/ruta/a/sprai-processor/src/mcp_server.py"]
    }
  }
}
```

Luego claudeai puede usar:
- `get_summary_metrics()` - Para obtener análisis
- `query_csv_fallback()` - Para acceder a datos específicos

### Opción 2: Usar vía línea de comandos

```bash
# Iniciar servidor en una terminal
python src/mcp_server.py

# En otra terminal, puedes comunicarte con el servidor
echo '...' | python src/mcp_server.py
```

## Variables de Entorno

Personaliza las rutas sin modificar código:

```bash
# Rutas por defecto
export SPRAI_DATA_DIR="/home/jfdominguez/IA_share/Sprai"
export SPRAI_DEV_DIR="/home/jfdominguez/IA_share/sprai-processor"

# Rutas personalizadas
export SPRAI_DATA_DIR="/datos/produccion"
export SPRAI_DEV_DIR="/proyectos/sprai"

python src/generate_kb.py
```

## Entendiendo el Flujo

```
Archivo Excel/CSV Raw
        ↓
    consolidar_sprais.py
        ↓
CSV Consolidado (metricas_consolidado.csv)
        ↓
    generate_kb.py
        ↓
JSON Knowledge Bases
├── agent_knowledge_base.json
└── fleet_knowledge_base.json
        ↓
    mcp_server.py
        ↓
Herramientas disponibles para Claude/LLMs
```

## Mantenimiento

### Actualizar datos regularmente

```bash
# Semanal: procesar nuevos datos
python src/consolidar_sprais.py -i datos/nuevos.xlsx
cp datos/nuevos_consolidado.csv ~/IA_share/Sprai/SprAIs\ metrics\ database_consolidado.csv

# Regenerar KBs
python src/generate_kb.py
```

### Limpiar archivos temporales

```bash
# Mantener solo los consolidados más recientes
cd datos/
rm -f *_consolidado.csv  # Excepto el más nuevo
```

### Verificar integridad

```bash
# Verifica que los archivos de entrada existan
ls -lh ~/IA_share/Sprai/SprAIs\ metrics\ database_consolidado.csv
ls -lh ~/IA_share/Sprai/Todas\ las\ maquinas.csv

# Verifica que las KBs se generaron
ls -lh agent_knowledge_base.json fleet_knowledge_base.json
```

## Troubleshooting

### Las KBs no se actualizan

```bash
# Verifica que DATA_DIR existe y tiene archivos consolidados
echo $SPRAI_DATA_DIR
ls -la $SPRAI_DATA_DIR/

# Si no existen, consolida primero
python src/consolidar_sprais.py -i datos/metricas.xlsx
```

### El servidor MCP no inicia

```bash
# Verifica que las dependencias estén instaladas
pip install mcp

# Ejecuta con output verbose
python -u src/mcp_server.py
```

### Los datos de ejemplo no se consolidanen

```bash
# Verifica la estructura del ejemplo
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx -v
```

Para más información, revisa:
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Cómo funciona internamente
- **[DATA_SCHEMA.md](DATA_SCHEMA.md)** - Formato esperado de datos
- **[MCP_SERVER.md](MCP_SERVER.md)** - Detalles del servidor MCP

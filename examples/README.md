# Datos de Ejemplo - SprAI Processor

Esta carpeta contiene **datos ficticios pero realistas** para probar el sistema sin datos de producción sensibles.

## Contenido

### `data/sample_metrics.xlsx`
Archivo Excel con métricas de ejemplo de 3 máquinas SprAI sobre febrero 2026.

**Estructura:**
- 3 hojas: SPRAI-DEMO-001, SPRAI-DEMO-002, SPRAI-DEMO-003
- ~30 filas por máquina con datos diarios
- Cultivos: soja, maíz
- Fechas: 2026-02-01 a 2026-02-28

**Datos incluidos:**
- Hectáreas en selectivo (8-30 ha/sesión)
- Modo día vs noche (50/50 aproximadamente)
- Diferentes lotes (Lote-A, Lote-B, Lote-C)
- Ahorros realistas (20-25%)

### `data/sample_fleet.csv`
Información de flota demo con 5 máquinas.

**Columnas:**
- Máquina
- Última actividad
- Total hectáreas selectivo
- Total hectáreas barbecho
- Total hectáreas soja
- Uso nocturno
- Especialidad

### `data/sample_output.csv`
Resultado esperado al consolidar `sample_metrics.xlsx`.

Este es el CSV consolidado que genera `consolidar_sprais.py` con --min-ha 8.0

**Estructura:**
- Datos agregados por (máquina, fecha, lote, cultivo)
- Contiene sesiones, hectáreas, desglose diurno/nocturno, ahorro

### `data/sample_knowledge_base.json`
Knowledge base completa generada desde datos de ejemplo.

Incluye:
- KPIs operativos
- Análisis temporal
- Análisis geográfico
- Análisis agronómico
- Análisis de eficiencia

## Cómo Usar

### 1. Procesar Datos de Ejemplo

```bash
cd /home/jfdominguez/IA_share/sprai-processor

# Consolidar el Excel de ejemplo
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx

# Verifica que se crea: examples/data/sample_metrics_consolidado.csv
ls -la examples/data/sample_metrics_consolidado.csv
```

### 2. Generar Knowledge Bases desde Ejemplo

```bash
# Configura variables de entorno para usar datos de ejemplo
export SPRAI_DATA_DIR="$(pwd)/examples/data"
export SPRAI_DEV_DIR="$(pwd)"

# Genera las KBs (necesita haber consolidado antes)
python src/generate_kb.py

# Verifica salida
ls -la agent_knowledge_base.json fleet_knowledge_base.json
```

### 3. Iniciar Servidor MCP con Datos de Ejemplo

```bash
# Con variables de entorno ya configuradas:
python src/mcp_server.py

# En otra terminal, puedes hacer consultas
# (requiere cliente MCP compatible)
```

### 4. Comparar con Salida Esperada

```bash
# Genera output
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx

# Compara columnas
head examples/data/sample_metrics_consolidado.csv
head examples/data/sample_output.csv

# Deberían ser similares (pueden variar por normalización)
```

## Estructura Realista

Los datos de ejemplo están diseñados para simular un escenario real:

```
SPRAI-DEMO-001:
- 30 sesiones en febrero
- Trabajó en 3 lotes diferentes
- Principalmente soja
- Mezcla de actividad diurna/nocturna
- Ahorro entre 20-25%

SPRAI-DEMO-002:
- 28 sesiones
- Más especializado en maíz
- Actividad principalmente diurna
- Mayor ahorro (24-25%)

SPRAI-DEMO-003:
- 25 sesiones
- Rotación entre cultivos
- Actividad nocturna más intensiva
- Ahorro variable (20-24%)
```

## Información Generada

Después de procesar, tendrás acceso a análisis como:

**KPIs Globales:**
- Total hectáreas: ~1,500 ha
- Ahorro promedio: ~23%
- Máquinas activas: 3
- Record 24h: ~120 ha

**Análisis Temporal:**
- Hectáreas por semana
- Hectáreas por cultivo por mes
- Promedios diarios de la semana

**Análisis Geográfico:**
- Rendimiento por lote
- Cultivos dominantes por área

**Análisis Agronómico:**
- Mix de cultivos
- Eficiencia por cultivo

**Rankings:**
- Top máquinas por hectáreas
- Especialistas por cultivo
- Actividad nocturna

## Casos de Uso para Testing

### Caso 1: Testing Básico

```bash
# Verifica que consolidación funciona
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx
# Debe crear sample_metrics_consolidado.csv sin errores
```

### Caso 2: Testing de KB

```bash
# Verifica que KBs se generan correctamente
export SPRAI_DATA_DIR="$(pwd)/examples/data"
python src/generate_kb.py
# Debe crear agent_knowledge_base.json y fleet_knowledge_base.json
```

### Caso 3: Testing de Servidor MCP

```bash
# Verifica que servidor inicia
timeout 5 python src/mcp_server.py || true
# Debe mostrar rutas sin errores
```

### Caso 4: Testing de Filtros

```bash
# Prueba diferentes filtros de hectáreas
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx --min-ha 5.0
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx --min-ha 15.0
# Diferentes resultados según filtro
```

## Modificar Datos de Ejemplo

Para crear tus propios datos de ejemplo:

1. Copia `sample_metrics.xlsx` a `sample_metrics_custom.xlsx`
2. Modifica en Excel según tus necesidades
3. Procesa: `python src/consolidar_sprais.py -i examples/data/sample_metrics_custom.xlsx`

## Datos Ficticios pero Realistas

### Por qué son útiles estos datos:

✅ **Sin sensibilidad:** Completamente inventados
✅ **Estructuralmente válidos:** Siguen esquema real
✅ **Numéricamente realistas:** Valores plausibles para agricultura
✅ **Completos:** Incluyen todos los campos normales
✅ **Escalables:** Puedes agregar más filas si necesitas más volumen

### Características que simulan realidad:

- Variabilidad en hectáreas por sesión (8-30 ha)
- Mezcla realista de cultivos según estación
- Ahorros en rango esperado (20-25%)
- Actividad más en ciertos días
- Rotación de lotes durante temporada
- Máquinas con especialidades diferentes

## Limpiar Datos Generados

Después de probar, puedes limpiar:

```bash
# Eliminar consolidados generados
rm examples/data/*_consolidado.csv

# Resetear a estado original
cd /home/jfdominguez/IA_share/sprai-processor
git checkout examples/data/  # Si estás usando git
```

## Próximos Pasos

Una vez entiendas el sistema con estos datos:

1. **Con tus propios datos:**
   ```bash
   python src/consolidar_sprais.py -i /ruta/a/tus/datos.xlsx
   ```

2. **Procesar en producción:**
   Sigue documentación en [USAGE.md](../docs/USAGE.md)

3. **Integrar con Claude:**
   Lee [MCP_SERVER.md](../docs/MCP_SERVER.md)

Para más detalles sobre estructura de datos, ver [DATA_SCHEMA.md](../docs/DATA_SCHEMA.md)

# Esquema de Datos - SprAI Processor

## Entrada Esperada

### Archivo Excel (Recomendado)

Estructura:
- **Múltiples hojas**, una por máquina
- **Nombre de la hoja** = Identificador de máquina (ej: "SPRAI-DEMO-001")
- **Columnas** con nombres variados (normalizadas automáticamente)

#### Columnas Esperadas (Variantes Soportadas)

| Dato | Variantes Soportadas | Tipo | Obligatorio | Ejemplo |
|------|----------------------|------|------------|---------|
| Hectáreas Selectivo | hectareasenselectivo, selectivo, ha_selectivo | float | ✅ | 24.5 |
| Fecha | fechadeinicio, fecha_inicio, fecha | date | ✅ | 2026-02-15 |
| Lote GPS | lotesgps, lote, lote_gps | string | ❌ | Lote-A-001 |
| Ha Día | hectareasenmododia, mododia, ha_dia | float | ❌ | 12.3 |
| Ha Noche | hectareasenmodonoche, modonoche, ha_noche | float | ❌ | 11.2 |
| Ahorro | ahorroreal, ahorro_real, ahorro | float | ❌ | 23.5 |

#### Columnas de Cultivos

| Cultivo | Variantes | Ejemplo |
|---------|-----------|---------|
| Barbecho | hectareasbarbecho | 0 |
| Soja | hectareassoja | 24.5 |
| Maíz | hectareasmaiz, hectaresmaiz | 10.0 |
| Algodón | hectareasalgodon | 0 |
| Maní | hectareasmani | 0 |

**Nota:** El script busca en cada fila qué cultivo tiene > 0 hectáreas. Si hay múltiples, toma el primero encontrado. Si ninguno > 0, asigna "N/D".

### Ejemplo de Excel Válido

```
HOJA: "SPRAI-DEMO-001"

| Fecha de Inicio | Hectáreas en Selectivo | Ha Día | Ha Noche | Hectáreas Soja | Ahorro Real | Lotes GPS |
|-----------------|------------------------|--------|----------|-----------------|------------|-----------|
| 2026-02-01      | 24.5                   | 12.3   | 12.2     | 24.5            | 23.5       | Lote-A    |
| 2026-02-02      | 18.2                   | 10.1   | 8.1      | 18.2            | 24.1       | Lote-B    |
| 2026-02-03      | 10.0                   | 5.5    | 4.5      | 10.0            | 22.8       | Lote-A    |
```

**Resultado después de consolidar (--min-ha 8.0):**

```csv
Maquina_Final,Fecha_Final,Lote_Final,Cultivo,Sesiones,Ha_Totales,Ha_Dia,Ha_Noche,Ahorro_Promedio
SPRAI-DEMO-001,2026-02-01,Lote-A,soja,1,24.5,12.3,12.2,23.5
SPRAI-DEMO-001,2026-02-02,Lote-B,soja,1,18.2,10.1,8.1,24.1
SPRAI-DEMO-001,2026-02-03,Lote-A,soja,1,10.0,5.5,4.5,22.8
```

### Archivo CSV

Similar a Excel, pero en un único archivo:
- **Debe tener columna con identificador de máquina** (se usa como "Maquina_Final")
- Soporta los mismos nombres de columnas variados

## Proceso de Normalización

El script realiza estas transformaciones:

### 1. Normalizar Nombres de Columnas

```python
# Entrada: "Hectáreas en Selectivo"
# Después de normalización:
# 1. Minúsculas: "hectáreas en selectivo"
# 2. Sin acentos: "hectareas en selectivo"
# 3. Solo alfanuméricos: "hectareasenelectivo" (sin espacios)

# Se busca en keywords: ["hectareasenselectivo", "selectivo"]
# ✅ Encontrada: "hectareasenelectivo" ⊃ "hectareasenselectivo"
```

### 2. Filtrar por Hectáreas Mínimas

```python
# --min-ha 8.0 (default)
# Solo incluye filas donde total_ha >= 8.0

# Si total_ha = 7.5 → EXCLUIDA
# Si total_ha = 8.0 → INCLUIDA
# Si total_ha = 8.1 → INCLUIDA
```

### 3. Determinar Cultivo

```python
# Lee columnas: hectareasbarbecho, hectareassoja, hectareasmaiz, etc.
# Toma el primero con valor > 0

# Ejemplo fila:
# - barbecho: 0
# - soja: 24.5  ← SELECCIONA "soja"
# - maiz: 0
# - algodon: 0
```

### 4. Limpiar Lotes

```python
# Entrada: "Lote-A-001 (observaciones)"
# Regex: ([A-Za-z0-9\-]+)
# Resultado: "Lote-A-001"

# Entrada: "L001"
# Resultado: "L001"
```

### 5. Extraer Fechas

```python
# Convierte a datetime automáticamente
# Soporta múltiples formatos:
# - "2026-02-15"
# - "15/02/2026"
# - "02-15-2026"

# Resultado final: tipo date (YYYY-MM-DD)
```

### 6. Agregar Datos

```python
# GROUP BY: Maquina_Final, Fecha_Final, Lote_Final, Cultivo
# AGGREGATE:
#   Sesiones: COUNT(total_ha)
#   Ha_Totales: SUM(total_ha)
#   Ha_Dia: SUM(ha_dia)
#   Ha_Noche: SUM(ha_noche)
#   Ahorro_Promedio: MEAN(ahorro_val)

# Ejemplo:
# Entrada:
# SPRAI-001, 2026-02-01, Lote-A, soja, 24.5 ha, 12.3 día, 12.2 noche, 23.5% ahorro
# SPRAI-001, 2026-02-01, Lote-A, soja, 15.0 ha, 7.5 día, 7.5 noche, 24.0% ahorro

# Resultado:
# SPRAI-001, 2026-02-01, Lote-A, soja, 2 sesiones, 39.5 ha, 19.8 día, 19.7 noche, 23.75% ahorro promedio
```

## Salida del Consolidador

### CSV Consolidado

Archivo: `{archivo_original}_consolidado.csv`

Columnas de salida:

| Columna | Tipo | Descripción | Ejemplo |
|---------|------|-------------|---------|
| Maquina_Final | string | Identificador de máquina | SPRAI-DEMO-001 |
| Fecha_Final | date | Fecha de la sesión | 2026-02-01 |
| Lote_Final | string | Identificador de lote | Lote-A |
| Cultivo | string | Cultivo procesado | soja |
| Sesiones | int | Cantidad de sesiones agregadas | 2 |
| Ha_Totales | float | Total hectáreas procesadas | 39.50 |
| Ha_Dia | float | Hectáreas en modo día | 19.80 |
| Ha_Noche | float | Hectáreas en modo noche | 19.70 |
| Ahorro_Promedio | float | Ahorro promedio en porcentaje | 23.75 |

**Separador:** `;` (punto y coma)
**Encoding:** UTF-8 con BOM
**Ejemplo:**
```csv
Maquina_Final;Fecha_Final;Lote_Final;Cultivo;Sesiones;Ha_Totales;Ha_Dia;Ha_Noche;Ahorro_Promedio
SPRAI-DEMO-001;2026-02-01;Lote-A;soja;1;24.50;12.30;12.20;23.50
SPRAI-DEMO-001;2026-02-02;Lote-B;soja;1;18.20;10.10;8.10;24.10
```

## Estructura de Knowledge Bases

### agent_knowledge_base.json

Análisis completo de métricas:

```json
{
  "1_gestion_operativa_kpis": {
    "total_hectareas_selectivas": 15234.50,
    "ahorro_medio_global_porcentaje": 23.45,
    "record_24h_hectareas": {
      "valor_maximo_has": 245.30,
      "fecha_record": "2026-02-15"
    },
    "balance_diurno_nocturno_hectareas": {
      "diurno_has": 8234.50,
      "nocturno_has": 7000.00
    }
  },
  "2_analisis_temporal_hectareas": {
    "mensual_por_cultivo_has_y_ahorro": {
      "('2026-02', 'soja')": {
        "Ha_Totales": 5432.10,
        "Ahorro_Promedio": 23.45
      }
    },
    "semanal_hectareas_totales": {
      "('2026', 7)": 1234.50
    },
    "dia_de_la_semana_promedios_has_y_ahorro": {
      "Monday": {
        "Ha_Totales": 234.50,
        "Ahorro_Promedio": 22.30
      }
    }
  },
  "3_analisis_geografico_nivel_lote": {
    "Lote-A": {
      "hectareas_totales": 5432.10,
      "ahorro_promedio_porcentaje": 23.50,
      "cultivo_dominante": "soja"
    }
  },
  "4_analisis_agronomico_hectareas": {
    "hectareas_por_ano": {
      "2025": 8000.00,
      "2026": 7234.50
    },
    "hectareas_por_cultivo_mix": {
      "soja": 12000.00,
      "maiz": 2500.00,
      "algodon": 734.50
    },
    "ahorro_por_cultivo_eficiencia": {
      "soja": 23.45,
      "maiz": 24.10,
      "algodon": 21.50
    }
  },
  "5_analisis_eficiencia_matriz_horaria": {
    "hectareas_dia_vs_noche_por_cultivo": {
      "soja": {
        "Ha_Dia": 8234.50,
        "Ha_Noche": 3765.50
      }
    }
  }
}
```

### fleet_knowledge_base.json

Información y rankings de flota:

```json
{
  "1_resumen_global_historico_hectareas": {
    "total_hectareas_selectivo": 15234.50,
    "total_hectareas_barbecho": 2000.00,
    "total_hectareas_soja": 12000.00,
    "cantidad_maquinas_activas": 45
  },
  "2_vistas_inteligentes_rankings_top10": {
    "top10_historico_hectareas_selectivo": [
      {"maquina": "SPRAI-001", "hectareas": 1234.50},
      {"maquina": "SPRAI-002", "hectareas": 1100.00}
    ],
    "especialistas_historicos_soja": [...]
  },
  "3_estado_de_la_red": {
    "maquinas_con_actividad_2026": [
      "SPRAI-001",
      "SPRAI-002"
    ]
  }
}
```

## Errores y Manejo

### Datos Incompletos

```python
# Si falta columna obligatoria (selectivo o fecha):
# → HOJA IGNORADA (sigue con siguiente hoja)

# Si ninguna hoja tiene datos válidos:
# → Error: "No se encontraron datos"
```

### Valores Inválidos

```python
# NaN en hectáreas → fillna(0)
# Fecha inválida → intenta parse, si falla → genera error
# Ahorro no numérico → coerce a NaN → fillna(0)
```

### Opciones de Filtrado

```python
# --min-ha 5.0   → Solo >= 5.0 ha
# --min-ha 0.0   → Incluye todo (sin filtro)
# --min-ha 100.0 → Solo muy grandes
```

## Validación

Antes de procesar, verifica:

```bash
# 1. Archivo existe
ls -lh archivo.xlsx

# 2. Formato válido (try consolidar)
python src/consolidar_sprais.py -i archivo.xlsx

# 3. Columnas presentes (busca en headers)
python -c "import pandas as pd; print(pd.read_excel('archivo.xlsx').columns.tolist())"

# 4. Datos no están vacíos
python -c "import pandas as pd; print(pd.read_excel('archivo.xlsx').info())"
```

## Mejores Prácticas

✅ **DO:**
- Usar nombres consistentes de máquinas en hojas
- Asegurar que los datos están en la hoja, no en filtros
- Usar formatos de fecha estándar
- Incluir todas las columnas de cultivo (aunque sean 0)

❌ **DON'T:**
- Dejar hojas vacías (serán ignoradas)
- Mezclar máquinas en una hoja
- Usar caracteres especiales en nombres de lotes
- Tener datos de encabezado en múltiples filas

Para más información sobre cómo procesar datos, revisa **[USAGE.md](USAGE.md)**.

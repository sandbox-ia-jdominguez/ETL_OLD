# Guía de Instalación - SprAI Processor

## Requisitos del Sistema

- **Python**: 3.10 o superior
- **Sistema operativo**: Linux, macOS o Windows
- **Espacio en disco**: ~100 MB mínimo
- **RAM**: 512 MB mínimo (1GB recomendado para archivos grandes)

## Instalación Paso a Paso

### 1. Clonar el Repositorio

```bash
# Con SSH (recomendado)
git clone git@github.com:username/sprai-processor.git
cd sprai-processor

# O con HTTPS
git clone https://github.com/username/sprai-processor.git
cd sprai-processor
```

### 2. Crear Entorno Virtual

Crear un entorno virtual aislado para evitar conflictos de dependencias:

**En Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**En Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

Verifica que el entorno esté activo (verás `(venv)` al inicio de tu terminal).

### 3. Actualizar pip

```bash
pip install --upgrade pip
```

### 4. Instalar Dependencias

```bash
pip install -r requirements.txt
```

Esto instalará:
- **pandas** >= 2.0.0 - Procesamiento de datos
- **openpyxl** >= 3.1.0 - Lectura de archivos Excel
- **mcp** >= 0.1.0 - Servidor MCP

### 5. Verificar Instalación

```bash
python -c "import pandas; import openpyxl; import mcp; print('✅ Dependencias instaladas correctamente')"
```

## Configuración (Opcional)

### Variables de Entorno

Puedes configurar las rutas de datos sin modificar el código:

**En Linux/macOS:**
```bash
# Agregar al archivo ~/.bashrc o ~/.zshrc
export SPRAI_DATA_DIR="/ruta/a/datos"
export SPRAI_DEV_DIR="/ruta/a/sprai-processor"
```

**En Windows:**
```bash
set SPRAI_DATA_DIR=C:\ruta\a\datos
set SPRAI_DEV_DIR=C:\ruta\a\sprai-processor
```

O establecer por sesión:
```bash
export SPRAI_DATA_DIR="/datos" && python src/generate_kb.py
```

## Verificación de Instalación

### Test 1: Estructura de Directorios

```bash
tree -L 2
# O sin tree:
find . -maxdepth 2 -type d
```

Deberías ver:
```
sprai-processor/
├── src/
├── scripts/
├── examples/
├── docs/
└── tests/
```

### Test 2: Consolidación con Datos de Ejemplo

```bash
python src/consolidar_sprais.py -i examples/data/sample_metrics.xlsx
```

**Resultado esperado:**
- Se crea `examples/data/sample_metrics_consolidado.csv`
- Mensaje: `✅ Consolidado generado`

### Test 3: Generación de Knowledge Base

```bash
export SPRAI_DATA_DIR="$(pwd)/examples/data"
export SPRAI_DEV_DIR="$(pwd)"
python src/generate_kb.py
```

**Resultado esperado:**
- Se crean `agent_knowledge_base.json` y `fleet_knowledge_base.json`
- Mensajes confirmando generación

### Test 4: Servidor MCP

```bash
timeout 5 python src/mcp_server.py || true
```

**Resultado esperado:**
- El servidor inicia sin errores
- Muestra rutas de configuración

## Solución de Problemas

### Error: "python3: command not found"

**Solución:** Instala Python desde https://www.python.org/ o usa tu gestor de paquetes:

```bash
# Ubuntu/Debian
sudo apt-get install python3 python3-pip

# macOS con Homebrew
brew install python3

# Windows: Descarga desde python.org
```

### Error: "No module named 'pandas'"

**Solución:** Las dependencias no se instalaron correctamente.

```bash
# Verifica que el virtualenv está activado
which python  # Debe mostrar /path/to/venv/bin/python

# Reinstala
pip install --upgrade -r requirements.txt
```

### Error: "Excel file format not supported"

**Causa:** openpyxl no está instalado

```bash
pip install openpyxl>=3.1.0
```

### El script no encuentra los archivos de datos

**Solución:** Configura las variables de entorno correctamente:

```bash
# Verifica las rutas
echo $SPRAI_DATA_DIR
echo $SPRAI_DEV_DIR

# O specifica la ruta completa en el comando
python src/consolidar_sprais.py -i /ruta/completa/archivo.xlsx
```

### Error: "FileNotFoundError" al generar KB

**Causa:** Los archivos consolidados no existen en DATA_DIR

**Solución:**
1. Primero consolida los archivos:
   ```bash
   python src/consolidar_sprais.py -i datos/metricas.xlsx
   ```
2. Copia el CSV consolidado a DATA_DIR:
   ```bash
   cp datos/metricas_consolidado.csv $SPRAI_DATA_DIR/SprAIs\ metrics\ database_consolidado.csv
   ```

## Desinstalación

Para remover completamente el proyecto:

```bash
# Desactivar el entorno virtual
deactivate

# Eliminar el directorio
cd ..
rm -rf sprai-processor
```

## Actualización

Para actualizar a la última versión:

```bash
cd sprai-processor
git pull origin main
pip install --upgrade -r requirements.txt
```

## Próximos Pasos

Una vez instalado, revisa:
- **[USAGE.md](USAGE.md)** - Ejemplos de uso
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Comprende cómo funciona
- **[DATA_SCHEMA.md](DATA_SCHEMA.md)** - Formato esperado de datos
- **[MCP_SERVER.md](MCP_SERVER.md)** - Integración con Claude

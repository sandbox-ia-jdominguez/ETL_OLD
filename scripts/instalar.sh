#!/bin/bash

# Instalador de SprAI Processor
# Configura el entorno y todas las dependencias

echo "📦 SprAI Processor - Instalador"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"

# Step 1: Check Python
echo "1️⃣  Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 no encontrado${NC}"
    echo "   Instala desde: https://www.python.org/"
    exit 1
fi
VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "   ${GREEN}✓${NC} Python $VERSION"

# Step 2: Create venv
echo ""
echo "2️⃣  Creando entorno virtual..."
cd "$PROJECT_DIR"
if [[ ! -d "venv" ]]; then
    python3 -m venv venv
    echo -e "   ${GREEN}✓${NC} Entorno creado"
else
    echo -e "   ${YELLOW}⚠${NC} Entorno ya existe"
fi

# Step 3: Activate venv
echo ""
echo "3️⃣  Activando entorno virtual..."
source venv/bin/activate
echo -e "   ${GREEN}✓${NC} Entorno activado"

# Step 4: Update pip
echo ""
echo "4️⃣  Actualizando pip..."
pip install --upgrade pip > /dev/null 2>&1
echo -e "   ${GREEN}✓${NC} pip actualizado"

# Step 5: Install dependencies
echo ""
echo "5️⃣  Instalando dependencias..."
pip install -r requirements.txt > /dev/null 2>&1
echo -e "   ${GREEN}✓${NC} Dependencias instaladas"

# Step 6: Make scripts executable
echo ""
echo "6️⃣  Haciendo scripts ejecutables..."
chmod +x "$SCRIPT_DIR"/*.sh
echo -e "   ${GREEN}✓${NC} Scripts habilitados"

# Step 7: Verify installation
echo ""
echo "7️⃣  Verificando instalación..."
bash "$SCRIPT_DIR/check_env.sh"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Instalación completada${NC}"
echo ""
echo "📌 Para empezar:"
echo "   1. Activa el entorno: source venv/bin/activate"
echo "   2. Configura rutas:"
echo "      export SPRAI_DATA_DIR=\"/ruta/a/datos\""
echo "      export SPRAI_DEV_DIR=\"$PROJECT_DIR\""
echo "   3. Consolida un archivo:"
echo "      python src/consolidar_sprais.py -i datos.xlsx"
echo "   4. Lee la documentación:"
echo "      cat docs/USAGE.md"

#!/bin/bash

# Verificador de entorno SprAI Processor
# Valida que todo esté configurado correctamente

echo "🔍 Verificando entorno SprAI Processor..."
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0

# Check Python
echo -n "📦 Python 3... "
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo -e "${GREEN}✓${NC} ($VERSION)"
else
    echo -e "${RED}✗${NC} No encontrado"
    ERRORS=$((ERRORS+1))
fi

# Check venv
echo -n "🔒 Virtualenv activado... "
if [[ -n "$VIRTUAL_ENV" ]]; then
    echo -e "${GREEN}✓${NC} ($VIRTUAL_ENV)"
else
    echo -e "${YELLOW}⚠${NC} No activado (ejecuta: source venv/bin/activate)"
fi

# Check pandas
echo -n "📊 pandas... "
if python3 -c "import pandas" 2>/dev/null; then
    VERSION=$(python3 -c "import pandas; print(pandas.__version__)")
    echo -e "${GREEN}✓${NC} ($VERSION)"
else
    echo -e "${RED}✗${NC} No instalado"
    ERRORS=$((ERRORS+1))
fi

# Check openpyxl
echo -n "📄 openpyxl... "
if python3 -c "import openpyxl" 2>/dev/null; then
    VERSION=$(python3 -c "import openpyxl; print(openpyxl.__version__)")
    echo -e "${GREEN}✓${NC} ($VERSION)"
else
    echo -e "${RED}✗${NC} No instalado"
    ERRORS=$((ERRORS+1))
fi

# Check mcp
echo -n "🔌 mcp... "
if python3 -c "import mcp" 2>/dev/null; then
    VERSION=$(python3 -c "import mcp; print(mcp.__version__ if hasattr(mcp, '__version__') else 'installed')")
    echo -e "${GREEN}✓${NC} ($VERSION)"
else
    echo -e "${RED}✗${NC} No instalado"
    ERRORS=$((ERRORS+1))
fi

# Check directories
echo ""
echo "📂 Directorios:"
echo -n "   sprai-processor... "
if [[ -d "src" && -d "docs" && -d "examples" ]]; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC} Estructura incompleta"
    ERRORS=$((ERRORS+1))
fi

# Check data directories
echo -n "   SPRAI_DATA_DIR... "
if [[ -n "$SPRAI_DATA_DIR" ]]; then
    if [[ -d "$SPRAI_DATA_DIR" ]]; then
        echo -e "${GREEN}✓${NC} ($SPRAI_DATA_DIR)"
    else
        echo -e "${RED}✗${NC} No existe: $SPRAI_DATA_DIR"
        ERRORS=$((ERRORS+1))
    fi
else
    echo -e "${YELLOW}⚠${NC} No configurado"
fi

echo -n "   SPRAI_DEV_DIR... "
if [[ -n "$SPRAI_DEV_DIR" ]]; then
    if [[ -d "$SPRAI_DEV_DIR" ]]; then
        echo -e "${GREEN}✓${NC} ($SPRAI_DEV_DIR)"
    else
        echo -e "${RED}✗${NC} No existe: $SPRAI_DEV_DIR"
        ERRORS=$((ERRORS+1))
    fi
else
    echo -e "${YELLOW}⚠${NC} No configurado"
fi

# Check scripts executable
echo ""
echo "🔐 Permisos:"
for script in scripts/*.sh; do
    echo -n "   $(basename $script)... "
    if [[ -x "$script" ]]; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${YELLOW}⚠${NC} No ejecutable (chmod +x)"
    fi
done

# Summary
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [[ $ERRORS -eq 0 ]]; then
    echo -e "${GREEN}✅ Todo está listo para usar SprAI Processor${NC}"
else
    echo -e "${RED}❌ Se encontraron $ERRORS error(es)${NC}"
    echo ""
    echo "Para corregir:"
    echo "  1. Crea virtualenv:  python3 -m venv venv"
    echo "  2. Actívalo:         source venv/bin/activate"
    echo "  3. Instala deps:     pip install -r requirements.txt"
    echo "  4. Configura vars:   export SPRAI_DATA_DIR=/ruta/datos"
    exit 1
fi

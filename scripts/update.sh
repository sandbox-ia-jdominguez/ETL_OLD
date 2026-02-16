#!/bin/bash

# Script de actualización del pipeline SprAI Processor
# Ejecuta: consolidación → generación KB → actualización de datos

set -e  # Salir si hay error

echo "🚀 SprAI Processor - Pipeline de Actualización"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"
SRC_DIR="$PROJECT_DIR/src"

# Validar entorno
echo "1️⃣  Validando entorno..."
if ! bash "$SCRIPT_DIR/check_env.sh" > /dev/null 2>&1; then
    echo -e "${RED}❌ Entorno incompleto${NC}"
    bash "$SCRIPT_DIR/check_env.sh"
    exit 1
fi
echo -e "${GREEN}✓ Entorno válido${NC}"

# Verificar que esté activado virtualenv
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo -e "${YELLOW}⚠️  Virtualenv no activado${NC}"
    echo "  Ejecuta: source venv/bin/activate"
    exit 1
fi

echo ""
echo "2️⃣  Consolidando métricas..."
if [[ -f "$SRC_DIR/consolidar_sprais.py" ]]; then
    # Buscar archivos Excel/CSV en directorio de datos
    DATA_DIR="${SPRAI_DATA_DIR:-.}"

    if [[ -f "$DATA_DIR/metricas.xlsx" ]]; then
        echo "   📊 Procesando: $DATA_DIR/metricas.xlsx"
        python "$SRC_DIR/consolidar_sprais.py" -i "$DATA_DIR/metricas.xlsx" --min-ha 8.0
        echo -e "${GREEN}✓ Consolidación completada${NC}"
    else
        echo -e "${YELLOW}⚠️  No hay archivos nuevos para procesar${NC}"
    fi
else
    echo -e "${RED}❌ consolidar_sprais.py no encontrado${NC}"
    exit 1
fi

echo ""
echo "3️⃣  Generando knowledge bases..."
if [[ -f "$SRC_DIR/generate_kb.py" ]]; then
    echo "   🧠 Analizando datos consolidados..."
    python "$SRC_DIR/generate_kb.py"
    echo -e "${GREEN}✓ Knowledge bases generadas${NC}"
else
    echo -e "${RED}❌ generate_kb.py no encontrado${NC}"
    exit 1
fi

echo ""
echo "4️⃣  Verificando archivos de salida..."
PROJECT_KB="$PROJECT_DIR/agent_knowledge_base.json"
FLEET_KB="$PROJECT_DIR/fleet_knowledge_base.json"

if [[ -f "$PROJECT_KB" ]]; then
    SIZE=$(du -h "$PROJECT_KB" | cut -f1)
    echo -e "   ${GREEN}✓${NC} agent_knowledge_base.json ($SIZE)"
else
    echo -e "   ${YELLOW}⚠${NC} agent_knowledge_base.json no encontrado"
fi

if [[ -f "$FLEET_KB" ]]; then
    SIZE=$(du -h "$FLEET_KB" | cut -f1)
    echo -e "   ${GREEN}✓${NC} fleet_knowledge_base.json ($SIZE)"
else
    echo -e "   ${YELLOW}⚠${NC} fleet_knowledge_base.json no encontrado"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Pipeline completado exitosamente${NC}"
echo ""
echo "📌 Próximos pasos:"
echo "   • Para ver métricas: python src/generate_kb.py"
echo "   • Para iniciar servidor: python src/mcp_server.py"
echo "   • Para más info: cat docs/USAGE.md"

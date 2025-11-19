#!/bin/bash

echo "🇵🇾 Sistema de Votantes - Configuración Automática"
echo "==============================================="

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado. Por favor instala Python 3.7 o superior."
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"

# Verificar pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 no está instalado. Instalando pip..."
    python3 -m ensurepip --upgrade
fi

echo "✅ pip encontrado: $(pip3 --version)"

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip3 install -r requirements.txt

# Crear carpetas si no existen
echo "📁 Creando estructura de carpetas..."
mkdir -p uploads
mkdir -p static/css
mkdir -p static/js

# Verificar permisos de la carpeta uploads
chmod 755 uploads

echo ""
echo "🎉 ¡Configuración completada!"
echo ""
echo "Para iniciar el sistema:"
echo "  python3 app.py"
echo ""
echo "Luego abre tu navegador en: http://localhost:5000"
echo ""
echo "👤 Usuarios por defecto:"
echo "  Administrador: admin / admin123"
echo "  Candidato: candidato / candidato123"
echo "  Colaborador: juan / colaborador123"
echo ""
echo "⚠️  IMPORTANTE: Cambia estas contraseñas en producción!"
echo ""
echo "🇵🇾 ¡Listo para usar con los colores de Paraguay!"
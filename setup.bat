@echo off
echo 🇵🇾 Sistema de Votantes - Configuración Automática
echo ===============================================

REM Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python no está instalado. Por favor instala Python 3.7 o superior.
    echo Descarga desde: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python encontrado
python --version

REM Verificar pip
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip no está instalado. Intentando instalar...
    python -m ensurepip --upgrade
)

echo ✅ pip encontrado
pip --version

REM Instalar dependencias
echo 📦 Instalando dependencias...
pip install -r requirements.txt

REM Crear carpetas si no existen
echo 📁 Creando estructura de carpetas...
if not exist uploads mkdir uploads
if not exist static mkdir static
if not exist static\css mkdir static\css
if not exist static\js mkdir static\js

echo.
echo 🎉 ¡Configuración completada!
echo.
echo Para iniciar el sistema:
echo   python app.py
echo.
echo Luego abre tu navegador en: http://localhost:5000
echo.
echo 👤 Usuarios por defecto:
echo   Administrador: admin / admin123
echo   Candidato: candidato / candidato123
echo   Colaborador: juan / colaborador123
echo.
echo ⚠️  IMPORTANTE: Cambia estas contraseñas en producción!
echo.
echo 🇵🇾 ¡Listo para usar con los colores de Paraguay!
pause
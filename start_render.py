#!/usr/bin/env python3
"""
Script de inicio para Render
Maneja la inicialización de la base de datos y configuración del entorno
"""

import os
import sys
import subprocess

def install_requirements():
    """Instala las dependencias requeridas"""
    try:
        print("Instalando dependencias...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencias instaladas correctamente")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error instalando dependencias: {e}")
        sys.exit(1)

def initialize_database():
    """Inicializa la base de datos si no existe"""
    try:
        print("Verificando base de datos...")
        # Ejecutar el script de inicialización
        import app
        print("✓ Base de datos verificada correctamente")
    except Exception as e:
        print(f"✗ Error inicializando base de datos: {e}")
        sys.exit(1)

def main():
    """Función principal de inicio"""
    print("="*50)
    print("🚀 Iniciando Sistema de Votaciones")
    print("="*50)
    
    # Verificar variables de entorno
    port = os.environ.get('PORT', '5000')
    env = os.environ.get('FLASK_ENV', 'development')
    
    print(f"📍 Puerto configurado: {port}")
    print(f"🌍 Entorno: {env}")
    
    # Instalar dependencias
    install_requirements()
    
    # Inicializar base de datos
    initialize_database()
    
    print("="*50)
    print("✅ Sistema listo para iniciar")
    print("="*50)

if __name__ == '__main__':
    main()
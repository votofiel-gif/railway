# 🗳️ Sistema de Gestión de Votantes

Sistema web completo para gestionar votantes en campañas electorales, con mapas interactivos, gestión de colaboradores, import/export Excel y panel de estadísticas.

## 🆕 Nuevas Funcionalidades

### ✅ Colores de Paraguay
- **Fondo temático**: Diseño con los colores oficiales de Paraguay (rojo, blanco y azul)
- **Animación sutil**: Fondo dinámico que resalta la identidad paraguaya

### ✅ Sistema de Contraseñas Persistente
## 🔐 Credenciales por Defecto

### Usuarios Iniciales del Sistema:

1. **👑 ADMINISTRADOR PRINCIPAL:**
   - **Usuario:** `admin`
   - **Contraseña:** `admin123`
   - **Permisos:** Control total del sistema

2. **🗳️ CANDIDATO PRINCIPAL:**
   - **Usuario:** `candidato`
   - **Contraseña:** `candidato123`
   - **Permisos:** Gestión de colaboradores

3. **👥 COLABORADORES DE EJEMPLO:**
   - `juan` / `colaborador123`
   - `maria` / `colaborador123`
   - `carlos` / `colaborador123`

## ⚠️ IMPORTANTE: Cambiar Contraseñas
Es **MUY IMPORTANTE** que cambies estas contraseñas por defecto antes de usar el sistema en producción.
- **No se resetea**: Las contraseñas y datos se preservan entre despliegues
- **Base de datos persistente**: Usuario y datos se mantienen en Render

### ✅ Importación y Exportación Excel
- **Importar desde Excel**: Carga masiva de votantes usando archivos .xlsx/.xls
- **Exportar a Excel**: Descarga todos los votantes en formato Excel
- **Plantilla incluida**: Descarga plantilla con formato correcto
- **Validación automática**: Verifica cédulas duplicadas y datos requeridos

## 📋 Características

### Para Colaboradores:
- ✅ Registro de votantes con datos personales
- 📱 Captura de teléfono y dirección
- 📍 Ubicación en mapa interactivo
- 📸 Subida de fotos
- 🏫 Registro de escuela de votación
- ✏️ Edición y eliminación de registros propios

### Para Candidatos:
- 📊 Dashboard con estadísticas generales
- 🏆 Ranking de desempeño de colaboradores
- 🗺️ Mapa general con todos los votantes
- 📈 Gráficos de rendimiento
- 👥 Gestión de colaboradores
- 📋 Informes detallados
- 📤 **NUEVO**: Importar votantes desde Excel
- 📥 **NUEVO**: Exportar votantes a Excel
- 📄 **NUEVO**: Descargar plantilla Excel

## 🚀 Instalación y Uso

### Requisitos Previos
- Python 3.7 o superior instalado en tu computadora
- Navegador web moderno (Chrome, Firefox, Edge)

### Paso 1: Instalar Python (si no lo tienes)

**Windows:**
1. Ve a https://www.python.org/downloads/
2. Descarga Python 3.11 o superior
3. Durante la instalación, marca "Add Python to PATH"
4. Instala normalmente

**Linux/Mac:**
Python generalmente viene preinstalado. Verifica con:
```bash
python3 --version
```

### Paso 2: Instalar las Dependencias

Abre una terminal o símbolo del sistema en la carpeta del proyecto y ejecuta:

**Windows:**
```bash
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
pip3 install -r requirements.txt
```

### Paso 3: Iniciar la Aplicación

**Windows:**
```bash
python app.py
```

**Linux/Mac:**
```bash
python3 app.py
```

### Paso 4: Acceder a la Aplicación

1. Abre tu navegador web
2. Ve a: http://localhost:5000
3. ¡Listo! Ya puedes usar la aplicación

## 👤 Usuarios de Prueba

La aplicación viene con usuarios precargados para que puedas probar:

### Candidato (Administrador):
- **Usuario:** `candidato`
- **Contraseña:** `admin123`
- **Permisos:** Ver todo, crear colaboradores, ver estadísticas, importar/exportar Excel

### Colaboradores:
- **Usuario:** `juan` / **Contraseña:** `colaborador123`
- **Usuario:** `maria` / **Contraseña:** `colaborador123`
- **Usuario:** `carlos` / **Contraseña:** `colaborador123`
- **Permisos:** Registrar y gestionar votantes

## 📤📥 Guía de Importación/Exportación Excel

### Importar Votantes

1. **Acceder**: Como candidato, ve al menú "Excel" → "Importar Votantes"
2. **Descargar plantilla**: Haz clic en "Descargar Plantilla Excel"
3. **Llenar datos**: Completa la plantilla con los datos de los votantes
   - **Columnas requeridas**: Nombre Completo, Cédula
   - **Columnas opcionales**: Teléfono, Dirección, Latitud, Longitud, Escuela, Notas
4. **Subir archivo**: Arrastra o selecciona tu archivo Excel
5. **Procesar**: El sistema validará automáticamente los datos
6. **Revisar**: Verás un resumen de votantes importados y errores

### Exportar Votantes

1. **Acceder**: Como candidato, ve al menú "Excel" → "Exportar Votantes"
2. **Descargar**: Se generará automáticamente un archivo Excel
3. **Contenido**: El archivo incluirá todos los votantes con sus datos completos

### Plantilla Excel

La plantilla contiene las siguientes columnas:
- **Nombre Completo** (requerido)
- **Cédula** (requerido, único)
- **Teléfono** (opcional)
- **Dirección** (opcional)
- **Latitud** (opcional, formato decimal)
- **Longitud** (opcional, formato decimal)
- **Escuela de Votación** (opcional)
- **Notas** (opcional)

## 📂 Estructura del Proyecto

```
sistema-votantes/
├── app.py                      # Servidor principal
├── database.db                 # Base de datos (se crea automáticamente)
├── requirements.txt            # Dependencias de Python (incluye pandas, openpyxl)
├── templates/                  # Páginas HTML
│   ├── base.html              # Template base con diseño paraguayo
│   ├── importar_votantes.html # Nueva página de importación Excel
│   ├── login.html
│   ├── dashboard_candidato.html
│   ├── dashboard_colaborador.html
│   ├── nuevo_votante.html
│   ├── editar_votante.html
│   ├── colaboradores.html
│   └── crear_colaborador.html
├── static/                     # Archivos estáticos
│   ├── css/
│   ├── js/
│   └── images/
├── uploads/                    # Fotos de votantes
└── README.md                   # Este archivo
```

## 🎯 Guía de Uso

### Como Administrador:

1. **Inicio de Sesión:** Ingresa con usuario `admin` y contraseña `admin123`
2. **Dashboard:** Verás todas las funciones de administración
3. **Gestión Completa:** Puedes crear candidatos, colaboradores y cambiar cualquier contraseña
4. **Control Total:** Acceso a todos los usuarios y funcionalidades del sistema

### Como Candidato:

1. **Inicio de Sesión:** Ingresa con usuario `candidato` y contraseña `candidato123`
2. **Dashboard:** Verás estadísticas totales y ranking de colaboradores
3. **Mapa General:** Visualiza todos los votantes registrados en el mapa
4. **Colaboradores:** Crea nuevos colaboradores o gestiona los existentes
5. **Informes:** Revisa el desempeño de cada colaborador
6. **📥 Importar Excel:** Carga masiva de votantes desde archivo Excel
7. **📤 Exportar Excel:** Descarga todos los votantes en formato Excel

### Como Colaborador:

1. **Inicio de Sesión:** Ingresa con tu usuario y contraseña
2. **Registrar Votante:**
   - Haz clic en "Nuevo Votante"
   - Completa los datos del votante
   - Haz clic en el mapa para marcar su casa
   - Sube una foto (opcional)
   - Guarda el registro
3. **Gestionar Votantes:** Edita o elimina tus registros desde "Mis Votantes"

## 🗺️ Uso del Mapa

- **Marcar Ubicación:** Haz clic en cualquier punto del mapa
- **El mapa usa tu ubicación:** Si permites el acceso, se centrará en tu ubicación
- **Marcadores:** Cada votante aparece como un marcador en el mapa
- **Información:** Haz clic en un marcador para ver los datos del votante

## 🔒 Seguridad y Permisos

### Jerarquía de Usuarios:
1. **👑 ADMINISTRADOR (Usuario Supremo)**
   - ✅ Puede crear candidatos y colaboradores
   - ✅ Puede cambiar cualquier contraseña del sistema
   - ✅ Acceso completo a todas las funciones
   - ✅ Control total del sistema

2. **🗳️ CANDIDATO**
   - ✅ Puede crear colaboradores
   - ✅ Puede cambiar contraseñas de colaboradores
   - ❌ NO puede crear otros candidatos
   - ❌ NO puede cambiar contraseña del administrador
   - ✅ Acceso completo a gestión de votantes

3. **👥 COLABORADOR**
   - ✅ Puede registrar y gestionar votantes
   - ✅ Solo puede editar sus propios registros
   - ❌ No puede crear otros usuarios
   - ❌ No puede acceder a funciones administrativas

### Características de Seguridad:
- Las contraseñas se almacenan encriptadas con hash SHA256
- Sistema de roles con verificación en cada transacción
- Los candidatos no pueden modificar la contraseña del administrador
- Control de acceso basado en la jerarquía de permisos
- La sesión expira al cerrar el navegador
- **Contraseñas persistentes**: No se resetean entre despliegues
- Validación de datos en importación Excel

## 📱 Características Técnicas

- **Framework:** Flask (Python)
- **Base de Datos:** SQLite (no requiere instalación adicional)
- **Mapas:** Leaflet con OpenStreetMap (gratuito)
- **Interfaz:** Bootstrap 5 (responsive)
- **Gráficos:** Chart.js
- **Iconos:** Font Awesome
- **Excel:** Pandas + OpenPyXL para importación/exportación
- **Diseño:** Colores oficiales de Paraguay

## 🌐 Despliegue en Render

Para subir este proyecto a GitHub y vincularlo con Render:

1. **Crear repositorio en GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Sistema de Votantes actualizado con colores de Paraguay y funcionalidad Excel"
   git remote add origin https://github.com/tu-usuario/sistema-votantes.git
   git push -u origin main
   ```

2. **Configurar en Render**:
   - Conectar el repositorio de GitHub
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
   - Variables de entorno: `FLASK_ENV=production`

3. **Persistencia de datos**:
   - Render ofrece almacenamiento persistente para la base de datos
   - Los usuarios y contraseñas se mantienen entre despliegues
   - Las fotos se almacenan en el sistema de archivos persistente

## 🛠️ Personalización

### Cambiar el Puerto (si 5000 está ocupado):

Edita la última línea de `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)  # Cambia 5000 por el puerto que quieras
```

### Cambiar Ubicación del Mapa por Defecto:

En `nuevo_votante.html` y `dashboard_candidato.html`, busca:
```javascript
map.setView([-25.2637, -57.5759], 13);  // Latitud, Longitud, Zoom
```

Cambia las coordenadas por las de tu ciudad.

### Personalizar Colores de Paraguay:

En `templates/base.html`, en la sección `:root`:
```css
--paraguay-red: #D52B1E;    /* Rojo oficial */
--paraguay-blue: #0033A0;   /* Azul oficial */
--paraguay-white: #FFFFFF;  /* Blanco oficial */
```

## 🐛 Solución de Problemas

### Error: "Puerto ya en uso"
Cambia el puerto en app.py o cierra otras aplicaciones que usen el puerto 5000

### Error: "No module named Flask"
Instala las dependencias: `pip install -r requirements.txt`

### Error: "Permission denied" en uploads/
Verifica que la carpeta uploads/ tenga permisos de escritura

### Error al importar Excel
- Verifica que el archivo sea .xlsx o .xls
- Asegúrate de que las columnas "Nombre Completo" y "Cédula" existan
- Revisa que las cédulas sean únicas
- Verifica que las coordenadas GPS sean números válidos

### El mapa no se carga
Verifica tu conexión a internet (los mapas se cargan desde OpenStreetMap)

## 📞 Contacto y Soporte

Si tienes problemas o preguntas, revisa:
1. Esta documentación
2. Los mensajes de error en la terminal
3. La consola del navegador (F12)

## 📄 Licencia

Este proyecto es de código abierto y puede ser usado libremente para campañas electorales.

---

**¡Éxito en tu campaña! 🇵🇾**

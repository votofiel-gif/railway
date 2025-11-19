import os
import sqlite3
from datetime import datetime
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory, send_file
import base64
import hashlib
import pandas as pd
import io
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

app = Flask(__name__)
app.secret_key = 'clave-secreta-super-segura-cambiar-en-produccion'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

def verify_password(password, stored_hash):
    """Verifica contraseña usando SHA256"""
    try:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        return password_hash == stored_hash
    except Exception as e:
        print(f"Error verificando contraseña: {e}")
        return False

# Crear carpeta uploads si no existe
os.makedirs('uploads', exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hashea la contraseña usando SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def log_actividad(accion, detalles='', ip_address=None):
    """Registra una actividad en el log del sistema"""
    try:
        conn = get_db()
        usuario_id = session.get('user_id', None) if session else None
        usuario_nombre = session.get('nombre', 'Sistema') if session else 'Sistema'
        usuario_rol = session.get('rol', 'Sin rol') if session else 'Sistema'
        
        conn.execute('''
            INSERT INTO logs_actividad (usuario_id, usuario_nombre, usuario_rol, accion, detalles, ip_address)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (usuario_id, usuario_nombre, usuario_rol, accion, detalles, ip_address))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error al registrar log: {e}")
        # No propagar el error para evitar interrumpir la funcionalidad principal



def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Tabla de configuración del sistema
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config_sistema (
            clave TEXT PRIMARY KEY,
            valor TEXT,
            fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Verificar si ya se inicializó el sistema
    cursor.execute('SELECT valor FROM config_sistema WHERE clave = "db_inicializada"')
    resultado = cursor.fetchone()
    
    # Tabla de usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            usuario TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo INTEGER DEFAULT 1,
            fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabla de votantes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            colaborador_id INTEGER NOT NULL,
            nombre_completo TEXT NOT NULL,
            numero_cedula TEXT,
            telefono TEXT,
            direccion TEXT,
            latitud REAL,
            longitud REAL,
            escuela_votacion TEXT,
            foto TEXT,
            notas TEXT,
            fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (colaborador_id) REFERENCES usuarios(id)
        )
    ''')
    
    # Tabla de logs de actividad
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs_actividad (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                usuario_nombre TEXT,
                usuario_rol TEXT,
                accion TEXT NOT NULL,
                detalles TEXT,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        ''')
        print("Tabla logs_actividad creada correctamente")
    except Exception as e:
        print(f"Error creando tabla logs_actividad: {e}")
        # Intentar crear la tabla sin foreign key si hay problemas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs_actividad (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                usuario_nombre TEXT,
                usuario_rol TEXT,
                accion TEXT NOT NULL,
                detalles TEXT,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT
            )
        ''')
    
    # Solo crear usuarios por defecto si NO se ha inicializado antes
    if not resultado:
        print("Inicializando base de datos por primera vez...")
        
        # Crear usuario ADMIN por defecto (USUARIO SUPREMO)
        try:
            cursor.execute(
                "INSERT INTO usuarios (nombre, usuario, password, rol) VALUES (?, ?, ?, ?)",
                ('Administrador Principal', 'admin', hash_password('admin123'), 'admin')
            )
            print("Usuario administrador creado exitosamente")
        except sqlite3.IntegrityError:
            print("Usuario administrador ya existe")
        
        # Crear usuario candidato por defecto con hash_password consistente
        try:
            cursor.execute(
                "INSERT INTO usuarios (nombre, usuario, password, rol) VALUES (?, ?, ?, ?)",
                ('Candidato Principal', 'candidato', hash_password('candidato123'), 'candidato')
            )
            print("Usuario candidato creado exitosamente")
        except sqlite3.IntegrityError:
            print("Usuario candidato ya existe")
        
        # Crear algunos colaboradores de ejemplo
        colaboradores_ejemplo = [
            ('Juan Pérez', 'juan', 'colaborador123'),
            ('María González', 'maria', 'colaborador123'),
            ('Carlos Rodríguez', 'carlos', 'colaborador123')
        ]
        
        for nombre, usuario, password in colaboradores_ejemplo:
            try:
                cursor.execute(
                    "INSERT INTO usuarios (nombre, usuario, password, rol, activo, fecha_creacion) VALUES (?, ?, ?, ?, ?, ?)",
                    (nombre, usuario, hash_password(password), 'colaborador', 1, datetime.now())
                )
                print(f"Colaborador {nombre} creado exitosamente")
            except sqlite3.IntegrityError:
                print(f"Colaborador {nombre} ya existe")
        
        # Marcar como inicializado
        cursor.execute(
            "INSERT INTO config_sistema (clave, valor, fecha_actualizacion) VALUES (?, ?, ?)",
            ('db_inicializada', '1', datetime.now())
        )
        
    else:
        print("Base de datos ya inicializada, preservando usuarios existentes")
    
    conn.commit()
    conn.close()
    print("Inicialización de base de datos completada")

@app.route('/')
def index():
    if 'user_id' in session:
        if session['rol'] in ['candidato', 'admin']:
            return redirect(url_for('dashboard_candidato'))
        else:
            return redirect(url_for('dashboard_colaborador'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        password = request.form['password']
        
        print(f"Intento de login: Usuario='{usuario}', Password='{password}'")
        
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM usuarios WHERE usuario = ? AND activo = 1',
            (usuario,)
        ).fetchone()
        
        if user:
            print(f"Usuario encontrado: ID={user['id']}, Nombre={user['nombre']}, Rol={user['rol']}")
            print(f"Password stored (first 20 chars): {user['password'][:20]}...")
            
            # Verificar contraseña
            password_match = verify_password(password, user['password'])
            print(f"Password verification result: {password_match}")
            
            if password_match:
                session['user_id'] = user['id']
                session['nombre'] = user['nombre']
                session['rol'] = user['rol']
                print("Login exitoso!")
                
                # Registrar log de login exitoso
                log_actividad('Login Exitoso', f'Usuario {user["usuario"]} inició sesión correctamente')
                
                flash(f'¡Bienvenido, {user["nombre"]}!', 'success')
                conn.close()
                return redirect(url_for('index'))
            else:
                print("Password incorrecto")
        else:
            print(f"Usuario '{usuario}' no encontrado o inactivo")
            
        conn.close()
        flash('Usuario o contraseña incorrectos', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    # Registrar log de logout
    if 'user_id' in session:
        log_actividad('Logout', f'Usuario {session.get("usuario", "desconocido")} cerró sesión')
    
    session.clear()
    flash('Sesión cerrada correctamente', 'success')
    return redirect(url_for('login'))

@app.route('/admin/logs')
def ver_logs():
    """Ruta para ver logs de actividad - Solo para admin"""
    if 'user_id' not in session or session['rol'] != 'admin':
        return redirect(url_for('login'))
    
    # Registrar vista de logs
    log_actividad('Vista de Logs', 'Usuario accedió al sistema de logs')
    
    conn = get_db()
    logs = conn.execute('''
        SELECT l.*, u.usuario as usuario_sistema
        FROM logs_actividad l
        LEFT JOIN usuarios u ON l.usuario_id = u.id
        ORDER BY l.fecha DESC
        LIMIT 100
    ''').fetchall()
    conn.close()
    
    return render_template('logs.html', logs=logs)

@app.route('/dashboard/candidato')
def dashboard_candidato():
    if 'user_id' not in session or session['rol'] not in ['candidato', 'admin']:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Estadísticas generales
    total_votantes = conn.execute('SELECT COUNT(*) as count FROM votantes').fetchone()['count']
    total_colaboradores = conn.execute(
        'SELECT COUNT(*) as count FROM usuarios WHERE rol = "colaborador" AND activo = 1'
    ).fetchone()['count']
    
    # Votantes por colaborador
    votantes_por_colaborador = conn.execute('''
        SELECT u.nombre, COUNT(v.id) as total
        FROM usuarios u
        LEFT JOIN votantes v ON u.id = v.colaborador_id
        WHERE u.rol = "colaborador" AND u.activo = 1
        GROUP BY u.id, u.nombre
        ORDER BY total DESC
    ''').fetchall()
    
    # Convertir Row objects a diccionarios para JSON serialization
    votantes_por_colaborador = [dict(row) for row in votantes_por_colaborador]
    
    # Todos los votantes para el mapa
    votantes = conn.execute('''
        SELECT v.*, u.nombre as colaborador
        FROM votantes v
        JOIN usuarios u ON v.colaborador_id = u.id
        WHERE v.latitud IS NOT NULL AND v.longitud IS NOT NULL
    ''').fetchall()
    
    # Convertir Row objects a diccionarios para JSON serialization
    votantes = [dict(row) for row in votantes]
    
    # Usuarios del sistema para administración (solo colaboradores para candidatos)
    if session['rol'] == 'admin':
        # Admin puede ver todos los usuarios
        usuarios_sistema = conn.execute('''
            SELECT id, nombre, usuario, rol
            FROM usuarios
            WHERE activo = 1
            ORDER BY rol DESC, nombre
        ''').fetchall()
    elif session['rol'] == 'candidato':
        # Candidato solo puede ver y cambiar contraseñas de colaboradores
        usuarios_sistema = conn.execute('''
            SELECT id, nombre, usuario, rol
            FROM usuarios
            WHERE activo = 1 AND rol = 'colaborador'
            ORDER BY nombre
        ''').fetchall()
    else:
        usuarios_sistema = []
    
    # Convertir Row objects a diccionarios para JSON serialization
    usuarios_sistema = [dict(row) for row in usuarios_sistema]
    
    conn.close()
    
    return render_template('dashboard_candidato.html',
                         total_votantes=total_votantes,
                         total_colaboradores=total_colaboradores,
                         votantes_por_colaborador=votantes_por_colaborador,
                         votantes=votantes,
                         usuarios_sistema=usuarios_sistema)

@app.route('/admin')
def dashboard_admin():
    if 'user_id' not in session or session['rol'] != 'admin':
        return redirect(url_for('login'))
    
    # Usar el mismo dashboard que candidato ya que tiene todas las funcionalidades
    return redirect(url_for('dashboard_candidato'))

@app.route('/dashboard/colaborador')
def dashboard_colaborador():
    if 'user_id' not in session or session['rol'] != 'colaborador':
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Votantes registrados por este colaborador
    votantes = conn.execute(
        'SELECT * FROM votantes WHERE colaborador_id = ? ORDER BY fecha_registro DESC',
        (session['user_id'],)
    ).fetchall()
    
    total_registrados = len(votantes)
    
    conn.close()
    
    return render_template('dashboard_colaborador.html',
                         votantes=votantes,
                         total_registrados=total_registrados)

@app.route('/colaborador/ubicaciones')
def vista_ubicaciones_colaborador():
    """Vista de ubicaciones GPS solo para colaboradores - solo sus propios votantes"""
    if 'user_id' not in session or session['rol'] != 'colaborador':
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Solo votantes con GPS del colaborador actual
    votantes_gps = conn.execute('''
        SELECT * FROM votantes 
        WHERE colaborador_id = ? AND latitud IS NOT NULL AND longitud IS NOT NULL
        ORDER BY nombre_completo
    ''', (session['user_id'],)).fetchall()
    
    # Convertir a diccionarios para JSON
    votantes_gps_list = []
    for votante in votantes_gps:
        votante_dict = dict(votante)
        votantes_gps_list.append(votante_dict)
    
    conn.close()
    
    return render_template('vista_ubicaciones_colaborador.html',
                         votantes_gps=votantes_gps_list)

# Rutas para cambio de contraseñas
@app.route('/cambiar-password', methods=['GET', 'POST'])
def cambiar_password():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        password_actual = request.form['password_actual']
        password_nuevo = request.form['password_nuevo']
        password_confirmar = request.form['password_confirmar']
        
        if password_nuevo != password_confirmar:
            flash('Las contraseñas nuevas no coinciden', 'error')
            return redirect(url_for('cambiar_password'))
        
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM usuarios WHERE id = ?',
            (session['user_id'],)
        ).fetchone()
        
        if not verify_password(password_actual, user['password']):
            flash('Contraseña actual incorrecta', 'error')
            conn.close()
            return redirect(url_for('cambiar_password'))
        
        # Cambiar contraseña
        conn.execute(
            'UPDATE usuarios SET password = ? WHERE id = ?',
            (hash_password(password_nuevo), session['user_id'])
        )
        conn.commit()
        conn.close()
        
        # Registrar log de cambio de contraseña personal
        log_actividad('Cambio de Contraseña Personal', 'El usuario cambió su propia contraseña')
        
        flash('Contraseña cambiada exitosamente', 'success')
        return redirect(url_for('index'))
    
    return render_template('cambiar_password.html')

@app.route('/admin/cambiar-password/<int:user_id>', methods=['GET', 'POST'])
def admin_cambiar_password(user_id):
    # Verificar que el usuario esté autenticado
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Verificar permisos según el rol
    if session['rol'] == 'admin':
        # Admin puede cambiar cualquier contraseña
        pass  # Permitir acceso
    # Candidato SOLO puede cambiar contraseñas de colaboradores
    elif session['rol'] == 'candidato':
        conn_check = get_db()
        target_user_check = conn_check.execute(
            'SELECT * FROM usuarios WHERE id = ?',
            (user_id,)
        ).fetchone()
        conn_check.close()
        
        # Si intenta cambiar contraseña de admin o candidato, denegar
        if target_user_check and target_user_check['rol'] in ['admin', 'candidato']:
            if target_user_check['rol'] == 'admin':
                flash('❌ No tienes permisos para cambiar la contraseña del Administrador', 'error')
            else:
                flash('❌ No tienes permisos para cambiar la contraseña de otros candidatos', 'error')
            return redirect(url_for('lista_colaboradores'))
        
        # Si no es colaborador, denegar
        if target_user_check and target_user_check['rol'] != 'colaborador':
            flash('❌ Solo puedes cambiar contraseñas de colaboradores', 'error')
            return redirect(url_for('lista_colaboradores'))
    # Otros roles no pueden acceder
    else:
        return redirect(url_for('login'))
    
    conn = get_db()
    target_user = conn.execute(
        'SELECT * FROM usuarios WHERE id = ?',
        (user_id,)
    ).fetchone()
    
    if not target_user:
        flash('Usuario no encontrado', 'error')
        conn.close()
        return redirect(url_for('lista_colaboradores'))
    
    if request.method == 'POST':
        password_nuevo = request.form['password_nuevo']
        password_confirmar = request.form['password_confirmar']
        
        if password_nuevo != password_confirmar:
            flash('Las contraseñas no coinciden', 'error')
            conn.close()
            return redirect(url_for('admin_cambiar_password', user_id=user_id))
        
        # Cambiar contraseña del usuario
        conn.execute(
            'UPDATE usuarios SET password = ? WHERE id = ?',
            (hash_password(password_nuevo), user_id)
        )
        conn.commit()
        conn.close()
        
        # Registrar log de cambio de contraseña
        log_actividad('Cambio de Contraseña', f'Cambió contraseña del usuario {target_user["nombre"]} ({target_user["usuario"]})')
        
        flash(f'Contraseña de {target_user["nombre"]} cambiada exitosamente', 'success')
        return redirect(url_for('lista_colaboradores'))
    
    conn.close()
    return render_template('admin_cambiar_password.html', target_user=target_user)

@app.route('/votante/nuevo', methods=['GET', 'POST'])
def nuevo_votante():
    if 'user_id' not in session or session['rol'] != 'colaborador':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        nombre_completo = request.form['nombre_completo']
        numero_cedula = request.form.get('numero_cedula', '').strip()
        telefono = request.form.get('telefono', '')
        direccion = request.form.get('direccion', '')
        latitud = request.form.get('latitud')
        longitud = request.form.get('longitud')
        escuela_votacion = request.form.get('escuela_votacion', '')
        notas = request.form.get('notas', '')
        
        # Validar cédula única
        if numero_cedula:
            conn = get_db()
            votante_existente = conn.execute(
                'SELECT id FROM votantes WHERE numero_cedula = ?',
                (numero_cedula,)
            ).fetchone()
            conn.close()
            
            if votante_existente:
                flash('Error: Esta cédula ya está registrada por otro votante', 'error')
                return render_template('nuevo_votante.html')
        
        # Procesar foto
        foto_filename = None
        if 'foto' in request.files:
            file = request.files['foto']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                foto_filename = f"{session['user_id']}_{timestamp}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], foto_filename))
        
        conn = get_db()
        try:
            conn.execute('''
                INSERT INTO votantes (colaborador_id, nombre_completo, numero_cedula, telefono, direccion,
                                     latitud, longitud, escuela_votacion, foto, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], nombre_completo, numero_cedula, telefono, direccion,
                  latitud if latitud else None, longitud if longitud else None,
                  escuela_votacion, foto_filename, notas))
            conn.commit()
            flash('Votante registrado exitosamente', 'success')
        except sqlite3.IntegrityError as e:
            flash('Error: La cédula ya existe. Por favor verifique los datos.', 'error')
            return render_template('nuevo_votante.html')
        finally:
            conn.close()
        
        return redirect(url_for('dashboard_colaborador'))
    
    return render_template('nuevo_votante.html')

@app.route('/votante/editar/<int:votante_id>', methods=['GET', 'POST'])
def editar_votante(votante_id):
    if 'user_id' not in session or session['rol'] != 'colaborador':
        return redirect(url_for('login'))
    
    conn = get_db()
    
    if request.method == 'POST':
        nombre_completo = request.form['nombre_completo']
        numero_cedula = request.form.get('numero_cedula', '').strip()
        telefono = request.form.get('telefono', '')
        direccion = request.form.get('direccion', '')
        latitud = request.form.get('latitud')
        longitud = request.form.get('longitud')
        escuela_votacion = request.form.get('escuela_votacion', '')
        notas = request.form.get('notas', '')
        
        # Validar cédula única (excluyendo el votante actual)
        if numero_cedula:
            votante_existente = conn.execute(
                'SELECT id FROM votantes WHERE numero_cedula = ? AND id != ?',
                (numero_cedula, votante_id)
            ).fetchone()
            
            if votante_existente:
                conn.close()
                flash('Error: Esta cédula ya está registrada por otro votante', 'error')
                votante = conn.execute(
                    'SELECT * FROM votantes WHERE id = ? AND colaborador_id = ?',
                    (votante_id, session['user_id'])
                ).fetchone()
                return render_template('editar_votante.html', votante=votante)
        
        # Procesar nueva foto si se sube
        foto_filename = request.form.get('foto_actual')
        if 'foto' in request.files:
            file = request.files['foto']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                foto_filename = f"{session['user_id']}_{timestamp}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], foto_filename))
        
        try:
            conn.execute('''
                UPDATE votantes 
                SET nombre_completo=?, numero_cedula=?, telefono=?, direccion=?, latitud=?, longitud=?,
                    escuela_votacion=?, foto=?, notas=?
                WHERE id=? AND colaborador_id=?
            ''', (nombre_completo, numero_cedula, telefono, direccion,
                  latitud if latitud else None, longitud if longitud else None,
                  escuela_votacion, foto_filename, notas, votante_id, session['user_id']))
            conn.commit()
            flash('Votante actualizado exitosamente', 'success')
        except sqlite3.IntegrityError:
            flash('Error: La cédula ya existe. Por favor verifique los datos.', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('dashboard_colaborador'))
    
    votante = conn.execute(
        'SELECT * FROM votantes WHERE id = ? AND colaborador_id = ?',
        (votante_id, session['user_id'])
    ).fetchone()
    conn.close()
    
    if not votante:
        flash('Votante no encontrado', 'error')
        return redirect(url_for('dashboard_colaborador'))
    
    return render_template('editar_votante.html', votante=votante)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/votante/eliminar/<int:votante_id>')
def eliminar_votante(votante_id):
    if 'user_id' not in session or session['rol'] != 'colaborador':
        return redirect(url_for('login'))
    
    conn = get_db()
    conn.execute('DELETE FROM votantes WHERE id = ? AND colaborador_id = ?',
                (votante_id, session['user_id']))
    conn.commit()
    conn.close()
    
    flash('Votante eliminado exitosamente', 'success')
    return redirect(url_for('dashboard_colaborador'))

@app.route('/api/votantes')
def api_votantes():
    if 'user_id' not in session or session['rol'] != 'candidato':
        return jsonify({'error': 'No autorizado'}), 403
    
    conn = get_db()
    votantes = conn.execute('''
        SELECT v.*, u.nombre as colaborador
        FROM votantes v
        JOIN usuarios u ON v.colaborador_id = u.id
        WHERE v.latitud IS NOT NULL AND v.longitud IS NOT NULL
    ''').fetchall()
    conn.close()
    
    votantes_list = []
    for v in votantes:
        votantes_list.append({
            'id': v['id'],
            'nombre': v['nombre_completo'],
            'telefono': v['telefono'],
            'direccion': v['direccion'],
            'lat': v['latitud'],
            'lng': v['longitud'],
            'escuela': v['escuela_votacion'],
            'colaborador': v['colaborador']
        })
    
    return jsonify(votantes_list)

@app.route('/colaboradores')
def lista_colaboradores():
    if 'user_id' not in session or session['rol'] not in ['admin', 'candidato']:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    if session['rol'] == 'admin':
        # Admin puede ver todos los usuarios
        colaboradores = conn.execute('''
            SELECT u.*, COUNT(v.id) as total_votantes
            FROM usuarios u
            LEFT JOIN votantes v ON u.id = v.colaborador_id
            GROUP BY u.id
            ORDER BY u.rol DESC, u.nombre ASC
        ''').fetchall()
    elif session['rol'] == 'candidato':
        # Candidato solo ve colaboradores
        colaboradores = conn.execute('''
            SELECT u.*, COUNT(v.id) as total_votantes
            FROM usuarios u
            LEFT JOIN votantes v ON u.id = v.colaborador_id
            WHERE u.rol = "colaborador"
            GROUP BY u.id
            ORDER BY total_votantes DESC
        ''').fetchall()
    else:
        # Otros roles no deberían llegar aquí
        colaboradores = []
    
    conn.close()
    
    return render_template('colaboradores.html', colaboradores=colaboradores)

@app.route('/colaborador/crear', methods=['GET', 'POST'])
def crear_colaborador():
    if 'user_id' not in session or session['rol'] not in ['admin', 'candidato']:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        nombre = request.form['nombre']
        usuario = request.form['usuario']
        password = request.form['password']
        
        # Determinar el rol basado en quién está creando el usuario
        if session['rol'] == 'admin':
            # Admin puede crear tanto candidatos como colaboradores
            rol_usuario = request.form.get('rol', 'colaborador')  # Por defecto colaborador si no se especifica
        elif session['rol'] == 'candidato':
            # Candidato SOLO puede crear colaboradores
            rol_usuario = 'colaborador'
            # Si alguien intenta forzar otro rol, ignorar y usar colaborador
            if request.form.get('rol') and request.form.get('rol') != 'colaborador':
                flash('❌ Solo puedes crear colaboradores', 'warning')
                rol_usuario = 'colaborador'
        else:
            # Otros roles no deberían llegar aquí
            flash('❌ No tienes permisos para crear usuarios', 'error')
            return redirect(url_for('lista_colaboradores'))
        
        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO usuarios (nombre, usuario, password, rol, activo, fecha_creacion) VALUES (?, ?, ?, ?, ?, ?)',
                (nombre, usuario, hash_password(password), rol_usuario, 1, datetime.now())
            )
            conn.commit()
            
            # Registrar log de creación de usuario
            log_actividad(f'Creación de Usuario', f'Creó usuario {usuario} ({nombre}) con rol {rol_usuario}')
            
            flash(f'Colaborador {nombre} creado exitosamente', 'success')
        except sqlite3.IntegrityError:
            flash('El usuario ya existe', 'error')
        conn.close()
        
        return redirect(url_for('lista_colaboradores'))
    
    return render_template('crear_colaborador.html')

@app.route('/buscar/votantes', methods=['GET', 'POST'])
def buscar_votantes():
    """Ruta para buscar votantes por nombre o cédula"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    votantes_encontrados = []
    busqueda_realizada = False
    
    if request.method == 'POST':
        busqueda_nombre = request.form.get('busqueda_nombre', '').strip()
        busqueda_cedula = request.form.get('busqueda_cedula', '').strip()
        
        conn = get_db()
        
        # Construir filtro adicional basado en el rol del usuario
        filtro_adicional = ""
        parametros = []
        
        if session['rol'] == 'colaborador':
            # Colaboradores solo pueden buscar en sus propios votantes
            filtro_adicional = " AND v.colaborador_id = ?"
            parametros.append(session['user_id'])
        
        # Lógica de búsqueda
        if busqueda_cedula:
            # Búsqueda por cédula (más específica)
            parametros_busqueda = [f'%{busqueda_cedula}%'] + parametros
            resultado = conn.execute(f'''
                SELECT v.*, u.nombre as colaborador
                FROM votantes v
                JOIN usuarios u ON v.colaborador_id = u.id
                WHERE v.numero_cedula LIKE ?{filtro_adicional}
                ORDER BY v.nombre_completo
            ''', parametros_busqueda).fetchall()
            
            # Si no encuentra por cédula exacta, busca por similitud
            if not resultado:
                resultado = conn.execute(f'''
                    SELECT v.*, u.nombre as colaborador
                    FROM votantes v
                    JOIN usuarios u ON v.colaborador_id = u.id
                    WHERE v.numero_cedula LIKE ?{filtro_adicional}
                    ORDER BY v.nombre_completo
                ''', parametros_busqueda).fetchall()
        
        elif busqueda_nombre:
            # Búsqueda por nombre
            parametros_busqueda = [f'%{busqueda_nombre}%'] + parametros
            resultado = conn.execute(f'''
                SELECT v.*, u.nombre as colaborador
                FROM votantes v
                JOIN usuarios u ON v.colaborador_id = u.id
                WHERE v.nombre_completo LIKE ?{filtro_adicional}
                ORDER BY v.nombre_completo
            ''', parametros_busqueda).fetchall()
        else:
            resultado = []
        
        conn.close()
        
        # Convertir resultados a diccionarios y manejar fechas
        for votante in resultado:
            votante_dict = dict(votante)
            votante_dict['colaborador'] = votante['colaborador']
            
            # Convertir fecha_registro a objeto datetime si existe
            if votante_dict.get('fecha_registro'):
                try:
                    # SQLite devuelve fechas como strings, las convertimos a datetime
                    if isinstance(votante_dict['fecha_registro'], str):
                        votante_dict['fecha_registro'] = datetime.strptime(
                            votante_dict['fecha_registro'], '%Y-%m-%d %H:%M:%S'
                        )
                except (ValueError, TypeError):
                    # Si no se puede convertir, mantener como string
                    pass
            
            votantes_encontrados.append(votante_dict)
        
        busqueda_realizada = True
    
    return render_template('buscar_votantes.html',
                         votantes_encontrados=votantes_encontrados,
                         busqueda_realizada=busqueda_realizada)

@app.route('/validar/cedula/<cedula>')
def validar_cedula(cedula):
    """API para validar si una cédula ya existe"""
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 403
    
    if not cedula:
        return jsonify({'valida': True, 'mensaje': 'Cédula válida'})
    
    conn = get_db()
    
    # Verificar si la cédula ya existe (excluyendo el votante actual si estamos editando)
    votante_actual = request.args.get('votante_id')
    if votante_actual:
        resultado = conn.execute(
            'SELECT id FROM votantes WHERE numero_cedula = ? AND id != ?',
            (cedula, votante_actual)
        ).fetchone()
    else:
        resultado = conn.execute(
            'SELECT id FROM votantes WHERE numero_cedula = ?',
            (cedula,)
        ).fetchone()
    
    conn.close()
    
    if resultado:
        return jsonify({
            'valida': False, 
            'mensaje': 'Esta cédula ya está registrada'
        })
    else:
        return jsonify({
            'valida': True, 
            'mensaje': 'Cédula disponible'
        })

@app.route('/api/buscar/votantes')
def api_buscar_votantes():
    """API para búsqueda en tiempo real de votantes"""
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 403
    
    busqueda = request.args.get('q', '')
    tipo = request.args.get('tipo', 'nombre')  # 'nombre' o 'cedula'
    
    if not busqueda:
        return jsonify([])
    
    conn = get_db()
    
    # Construir filtro adicional basado en el rol del usuario
    filtro_adicional = ""
    parametros = [f'%{busqueda}%']
    
    if session['rol'] == 'colaborador':
        # Colaboradores solo pueden buscar en sus propios votantes
        filtro_adicional = " AND v.colaborador_id = ?"
        parametros.append(session['user_id'])
    
    if tipo == 'cedula':
        resultados = conn.execute(f'''
            SELECT v.id, v.nombre_completo, v.numero_cedula, v.telefono, 
                   v.direccion, v.fecha_registro
            FROM votantes v
            WHERE v.numero_cedula LIKE ?{filtro_adicional}
            ORDER BY v.nombre_completo
            LIMIT 10
        ''', parametros).fetchall()
    else:
        resultados = conn.execute(f'''
            SELECT v.id, v.nombre_completo, v.numero_cedula, v.telefono,
                   v.direccion, v.fecha_registro
            FROM votantes v
            WHERE v.nombre_completo LIKE ?{filtro_adicional}
            ORDER BY v.nombre_completo
            LIMIT 10
        ''', parametros).fetchall()
    
    conn.close()
    
    resultados_list = []
    for r in resultados:
        # Convertir fecha si existe
        fecha_str = ''
        if r['fecha_registro']:
            try:
                # Formatear fecha para mostrar
                fecha_obj = datetime.strptime(r['fecha_registro'], '%Y-%m-%d %H:%M:%S')
                fecha_str = fecha_obj.strftime('%d/%m/%Y')
            except (ValueError, TypeError):
                fecha_str = str(r['fecha_registro'])
        
        resultados_list.append({
            'id': r['id'],
            'nombre': r['nombre_completo'],
            'cedula': r['numero_cedula'],
            'telefono': r['telefono'],
            'direccion': r['direccion'],
            'fecha': fecha_str
        })
    
    return jsonify(resultados_list)

@app.route('/movil')
def movil():
    """Interfaz móvil para uso en campo"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('movil.html')

@app.route('/api/movil/registrar')
def api_movil_registrar():
    """API simplificada para registro móvil"""
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 403
    
    # Aquí iría la lógica simplificada para registro móvil
    return jsonify({
        'status': 'success',
        'message': 'Función en desarrollo',
        'funciones_disponibles': [
            'Búsqueda rápida',
            'Registro con GPS automático',
            'Sincronización offline',
            'Captura de fotos simplificada'
        ]
    })

@app.route('/api/sync-offline-data')
def sync_offline_data():
    """API para sincronización de datos offline"""
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 403
    
    # Lógica para sincronizar datos almacenados offline
    return jsonify({'sync': 'completed'})

@app.route('/exportar/votantes')
def exportar_votantes():
    """Exportar votantes a Excel - Solo para candidatos y admin"""
    if 'user_id' not in session or session['rol'] not in ['candidato', 'admin']:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Obtener todos los votantes con información del colaborador
    if session['rol'] == 'admin':
        # Admin puede exportar todos los votantes
        votantes = conn.execute('''
            SELECT 
                v.id,
                v.nombre_completo,
                v.numero_cedula,
                v.telefono,
                v.direccion,
                v.latitud,
                v.longitud,
                v.escuela_votacion,
                v.notas,
                v.fecha_registro,
                u.nombre as colaborador,
                u.usuario as usuario_colaborador
            FROM votantes v
            JOIN usuarios u ON v.colaborador_id = u.id
            ORDER BY v.fecha_registro DESC
        ''').fetchall()
    else:
        # Candidato puede ver todos los votantes
        votantes = conn.execute('''
            SELECT 
                v.id,
                v.nombre_completo,
                v.numero_cedula,
                v.telefono,
                v.direccion,
                v.latitud,
                v.longitud,
                v.escuela_votacion,
                v.notas,
                v.fecha_registro,
                u.nombre as colaborador,
                u.usuario as usuario_colaborador
            FROM votantes v
            JOIN usuarios u ON v.colaborador_id = u.id
            ORDER BY v.fecha_registro DESC
        ''').fetchall()
    
    conn.close()
    
    # Convertir a DataFrame de pandas
    data = []
    for votante in votantes:
        data.append({
            'ID': votante['id'],
            'Nombre Completo': votante['nombre_completo'],
            'Cédula': votante['numero_cedula'] or '',
            'Teléfono': votante['telefono'] or '',
            'Dirección': votante['direccion'] or '',
            'Latitud': votante['latitud'] or '',
            'Longitud': votante['longitud'] or '',
            'Escuela de Votación': votante['escuela_votacion'] or '',
            'Notas': votante['notas'] or '',
            'Fecha Registro': votante['fecha_registro'],
            'Colaborador': votante['colaborador'],
            'Usuario Colaborador': votante['usuario_colaborador']
        })
    
    df = pd.DataFrame(data)
    
    # Crear archivo Excel en memoria
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Votantes', index=False)
        
        # Obtener el workbook y worksheet para formatear
        workbook = writer.book
        worksheet = writer.sheets['Votantes']
        
        # Ajustar ancho de columnas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    
    # Registrar log de exportación
    log_actividad('Exportación de Votantes', f'Exportó {len(data)} votantes a Excel')
    
    # Crear nombre del archivo con fecha
    fecha_actual = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'votantes_export_{fecha_actual}.xlsx'
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )

@app.route('/importar/votantes', methods=['GET', 'POST'])
def importar_votantes():
    """Importar votantes desde Excel - Solo para candidatos y admin"""
    if 'user_id' not in session or session['rol'] not in ['candidato', 'admin']:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        if 'archivo_excel' not in request.files:
            flash('No se seleccionó ningún archivo', 'error')
            return redirect(url_for('importar_votantes'))
        
        file = request.files['archivo_excel']
        
        if file.filename == '':
            flash('No se seleccionó ningún archivo', 'error')
            return redirect(url_for('importar_votantes'))
        
        if not file.filename.endswith(('.xlsx', '.xls')):
            flash('Solo se permiten archivos Excel (.xlsx, .xls)', 'error')
            return redirect(url_for('importar_votantes'))
        
        try:
            # Leer archivo Excel
            df = pd.read_excel(file)
            
            # Validar columnas requeridas
            columnas_requeridas = ['Nombre Completo', 'Cédula']
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            
            if columnas_faltantes:
                flash(f'Columnas faltantes en el archivo: {", ".join(columnas_faltantes)}', 'error')
                return redirect(url_for('importar_votantes'))
            
            # Validar y limpiar datos
            df = df.fillna('')  # Rellenar valores vacíos
            
            conn = get_db()
            errores = []
            importados = 0
            
            for index, row in df.iterrows():
                try:
                    # Validar datos requeridos
                    if not row['Nombre Completo'] or not row['Cédula']:
                        errores.append(f"Fila {index + 1}: Nombre y Cédula son requeridos")
                        continue
                    
                    # Verificar si la cédula ya existe
                    cedula_existente = conn.execute(
                        'SELECT id FROM votantes WHERE numero_cedula = ?',
                        (str(row['Cédula']),)
                    ).fetchone()
                    
                    if cedula_existente:
                        errores.append(f"Fila {index + 1}: La cédula {row['Cédula']} ya existe")
                        continue
                    
                    # Insertar votante
                    conn.execute('''
                        INSERT INTO votantes (
                            colaborador_id, nombre_completo, numero_cedula, telefono, 
                            direccion, latitud, longitud, escuela_votacion, notas
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        session['user_id'],  # El usuario que está importando será el colaborador
                        str(row['Nombre Completo']),
                        str(row['Cédula']),
                        str(row.get('Teléfono', '')),
                        str(row.get('Dirección', '')),
                        float(row['Latitud']) if row.get('Latitud') and str(row['Latitud']).strip() else None,
                        float(row['Longitud']) if row.get('Longitud') and str(row['Longitud']).strip() else None,
                        str(row.get('Escuela de Votación', '')),
                        str(row.get('Notas', ''))
                    ))
                    
                    importados += 1
                    
                except Exception as e:
                    errores.append(f"Fila {index + 1}: Error - {str(e)}")
            
            conn.commit()
            conn.close()
            
            # Preparar mensaje de resultado
            mensaje = f'Importación completada: {importados} votantes importados'
            if errores:
                mensaje += f'\n\nErrores encontrados:\n' + '\n'.join(errores[:10])  # Mostrar solo los primeros 10 errores
                if len(errores) > 10:
                    mensaje += f'\n... y {len(errores) - 10} errores más'
            
            flash(mensaje, 'success' if importados > 0 else 'warning')
            
            # Registrar log de importación
            log_actividad('Importación de Votantes', f'Importó {importados} votantes desde Excel')
            
        except Exception as e:
            flash(f'Error al procesar el archivo: {str(e)}', 'error')
    
    return render_template('importar_votantes.html')

@app.route('/template/descargar')
def descargar_template():
    """Descargar plantilla Excel para importar votantes"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Crear DataFrame con las columnas requeridas
    template_data = {
        'Nombre Completo': ['Ejemplo Juan Pérez'],
        'Cédula': ['12345678'],
        'Teléfono': ['+595981234567'],
        'Dirección': ['Calle example 123, Asunción'],
        'Latitud': [-25.2637],
        'Longitud': [-57.5759],
        'Escuela de Votación': ['Escuela Básica N° 123'],
        'Notas': ['Votante de ejemplo']
    }
    
    df = pd.DataFrame(template_data)
    
    # Crear archivo Excel en memoria
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Plantilla Votantes', index=False)
        
        # Formatear el worksheet
        workbook = writer.book
        worksheet = writer.sheets['Plantilla Votantes']
        
        # Ajustar ancho de columnas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='plantilla_votantes.xlsx'
    )

def verificar_tablas():
    """Verifica y crea las tablas necesarias si no existen"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Verificar si existe la tabla logs_actividad
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='logs_actividad'")
    if not cursor.fetchone():
        print("Tabla logs_actividad no existe, creando...")
        try:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS logs_actividad (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER,
                    usuario_nombre TEXT,
                    usuario_rol TEXT,
                    accion TEXT NOT NULL,
                    detalles TEXT,
                    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                    ip_address TEXT
                )
            ''')
            conn.commit()
            print("Tabla logs_actividad creada exitosamente")
        except Exception as e:
            print(f"Error al crear tabla logs_actividad: {e}")
    
    conn.close()

if __name__ == '__main__':
    if not os.path.exists('database.db'):
        print("Base de datos no existe, inicializando...")
        init_db()
    else:
        print("Base de datos existe, verificando tablas...")
        verificar_tablas()
    
@app.route('/debug/users')
def debug_users():
    """Ruta temporal para debuggear usuarios en la base de datos"""
    if request.args.get('secret') != 'DEBUG2025':
        return "Acceso denegado", 403
    
    conn = get_db()
    users = conn.execute('SELECT id, nombre, usuario, password, rol FROM usuarios').fetchall()
    conn.close()
    
    result = "<h1>Debug: Usuarios en la Base de Datos</h1><br>"
    for user in users:
        # No mostrar contraseñas completas por seguridad
        password_preview = user['password'][:20] + "..." if len(user['password']) > 20 else user['password']
        result += f"ID: {user['id']} | Nombre: {user['nombre']} | Usuario: {user['usuario']} | Rol: {user['rol']} | Password: {password_preview}<br>"
    
    return result

if __name__ == '__main__':
    # Inicializar base de datos
    print("Iniciando sistema de gestión de votantes...")
    init_db()
    
    # Configuración compatible con Render
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port)

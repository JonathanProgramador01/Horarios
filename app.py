from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
import pymysql
import pymysql.cursors
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

load_dotenv()  # carga variables del .env





app = Flask(__name__)
app.config['SECRET_KEY'] = 'CACA'

# Configuración de la conexión MySQL DIRECTA
db_config = {
    'host': 'localhost',
    'user': 'root',  # Cambia por tu usuario
    'password': os.getenv("CONTRASEÑA"),  # Cambia por tu contraseña
    'database': 'EscuelaDB',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'


class User(UserMixin):
    def __init__(self, id, username, email, rol='estudiante'):
        self.id = id
        self.username = username
        self.email = email
        self.rol = rol


@login_manager.user_loader
def load_user(user_id):
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, username, email, rol FROM Usuarios WHERE id = %s", (user_id,))
            user_data = cursor.fetchone()
            if user_data:
                return User(id=user_data['id'], username=user_data['username'],
                            email=user_data['email'], rol=user_data['rol'])
    finally:
        connection.close()
    return None


def get_db_connection():
    return pymysql.connect(**db_config)


# Obtener carreras desde la base de datos
def get_carreras():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, nombre FROM Carreras ORDER BY nombre")
            carreras = cursor.fetchall()
            return carreras
    finally:
        connection.close()


# Rutas de la aplicación
@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    # Obtener carreras desde la base de datos
    carreras = get_carreras()

    if request.method == 'POST':
        # Datos comunes para todos los usuarios
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        rol = request.form['rol']  # estudiante o profesor

        # Datos específicos según el rol
        nombre = request.form['nombre']
        apellido = request.form['apellido']

        # Validaciones básicas
        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'error')
            return render_template('register.html', carreras=carreras, rol_seleccionado=rol)

        connection = get_db_connection()
        try:
            with connection.cursor() as cursor:
                # Verificar si el usuario ya existe
                cursor.execute("SELECT id FROM Usuarios WHERE username = %s OR email = %s", (username, email))
                existing_user = cursor.fetchone()

                if existing_user:
                    flash('El nombre de usuario o email ya existe', 'error')
                    return render_template('register.html', carreras=carreras, rol_seleccionado=rol)

                # Crear nuevo usuario en la tabla Usuarios
                password_hash = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO Usuarios (username, email, password_hash, rol) VALUES (%s, %s, %s, %s)",
                    (username, email, password_hash, rol)
                )
                user_id = cursor.lastrowid

                # Crear registro según el rol
                if rol == 'estudiante':
                    # Datos específicos de estudiante
                    carrera_id = request.form['carrera_id']
                    semestre_actual = request.form['semestre_actual']
                    matricula = f"EST{user_id:06d}"  # Generar matrícula automática

                    cursor.execute(
                        """INSERT INTO Estudiantes (usuario_id, nombre, apellido, matricula, carrera_id, semestre_actual) 
                        VALUES (%s, %s, %s, %s, %s, %s)""",
                        (user_id, nombre, apellido, matricula, carrera_id, semestre_actual)
                    )
                    flash('Registro de estudiante exitoso. Ahora puedes iniciar sesión.', 'success')

                elif rol == 'profesor':
                    # Datos específicos de profesor
                    correo = request.form.get('correo', email)  # Usar el email principal si no se especifica otro
                    departamento = request.form['departamento']

                    cursor.execute(
                        """INSERT INTO Profesores (usuario_id, nombre, apellido, correo, departamento) 
                        VALUES (%s, %s, %s, %s, %s)""",
                        (user_id, nombre, apellido, correo, departamento)
                    )
                    flash('Registro de profesor exitoso. Ahora puedes iniciar sesión.', 'success')

                connection.commit()
                return redirect(url_for('login'))

        except Exception as e:
            connection.rollback()
            flash(f'Error al registrar el usuario: {str(e)}', 'error')
        finally:
            connection.close()

    return render_template('register.html', carreras=carreras)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = True if request.form.get('remember') else False

        connection = get_db_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, username, email, password_hash, rol FROM Usuarios WHERE username = %s",
                    (username,)
                )
                user_data = cursor.fetchone()

                if user_data and check_password_hash(user_data['password_hash'], password):
                    user = User(id=user_data['id'], username=user_data['username'],
                                email=user_data['email'], rol=user_data['rol'])
                    login_user(user, remember=remember)
                    flash(f'¡Bienvenido {user.username}!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Usuario o contraseña incorrectos', 'error')
        finally:
            connection.close()

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            if current_user.rol == 'estudiante':
                cursor.execute("""
                    SELECT u.username, u.email, u.rol, e.nombre, e.apellido, e.matricula, 
                           e.semestre_actual, c.nombre as carrera_nombre
                    FROM Usuarios u
                    JOIN Estudiantes e ON u.id = e.usuario_id
                    LEFT JOIN Carreras c ON e.carrera_id = c.id
                    WHERE u.id = %s
                """, (current_user.id,))
                user_info = cursor.fetchone()

            elif current_user.rol == 'profesor':
                cursor.execute("""
                    SELECT u.username, u.email, u.rol, p.nombre, p.apellido, p.correo, p.departamento
                    FROM Usuarios u
                    JOIN Profesores p ON u.id = p.usuario_id
                    WHERE u.id = %s
                """, (current_user.id,))
                user_info = cursor.fetchone()
            else:
                # Para admin u otros roles
                cursor.execute("""
                    SELECT username, email, rol FROM Usuarios WHERE id = %s
                """, (current_user.id,))
                user_info = cursor.fetchone()

    finally:
        connection.close()

    return render_template('dashboard.html', user_info=user_info, rol=current_user.rol)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
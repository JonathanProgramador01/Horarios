import mysql.connector
from mysql.connector import Error
from faker import Faker
import random
import sys

# --- CONFIGURACIÓN ---
# ¡Modifica estos datos con los de tu servidor MySQL!
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Jonathan0011.',  # <-- PON TU CONTRASEÑA AQUÍ
    'database': ''
}

# --- PARÁMETROS DE GENERACIÓN ---
# ¡Controla la escala de tu universo!
NUM_PROFESORES = 75
NUM_ESTUDIANTES = 1500  # Aumenta para una carga masiva

# Inicializa Faker para generar datos en español
fake = Faker('es_ES')

# =================================================================================
#  CEREBRO DEL SISTEMA: DEFINICIÓN DE PLANES DE ESTUDIO COMPLETOS
# =================================================================================
PLANES_DE_ESTUDIO = {
    'CINE01': {'dep': 'Diseño, Arte y Humanidades',
               'mat': [['CINE101', 'CINE102', 'ART102', 'TC102'], ['CINE201', 'DCV201', 'ART101', 'TC101']]},
    'DER01': {'dep': 'Ciencias Sociales',
              'mat': [['DER101', 'DER102', 'DER103', 'TC102'], ['DER201', 'DER202', 'DER203', 'TC101'],
                      ['DER301', 'DER302', 'ECO201', 'TC105']]},
    'DCV01': {'dep': 'Diseño, Arte y Humanidades',
              'mat': [['ART101', 'ART102', 'DCV103', 'TC102'], ['DCV201', 'DCV202', 'CINE102', 'TC101']]},
    'ENG01': {'dep': 'Diseño, Arte y Humanidades',
              'mat': [['ENG101', 'ENG102', 'TC102', 'PED101'], ['ENG201', 'PED201', 'PSI103', 'TC101']]},
    'ISC01': {'dep': 'Ingeniería y Ciencias Exactas',
              'mat': [['ING101', 'ISC102', 'ISC103', 'TC102', 'ING103'], ['ING201', 'ISC202', 'ISC203', 'ING102'],
                      ['ISC301', 'ISC302', 'ISC303', 'ING202']]},
    'PED01': {'dep': 'Ciencias Sociales',
              'mat': [['PED101', 'PED102', 'PSI103', 'TC102'], ['PED201', 'PSI201', 'TC101', 'TC104']]},
    'PDEP01': {'dep': 'Ciencias de la Salud',
               'mat': [['PDEP101', 'PDEP102', 'FIS102', 'TC102'], ['SAL101', 'NUT101', 'PED201']]},
    'PSI01': {'dep': 'Ciencias Sociales',
              'mat': [['PSI101', 'PSI102', 'PSI103', 'TC102'], ['PSI201', 'PED102', 'TC101', 'TC104']]},
    'RI01': {'dep': 'Ciencias Sociales',
             'mat': [['RI101', 'RI102', 'ECO201', 'TC102'], ['RI201', 'DER101', 'ECO202', 'TC101']]},
    'ADM01': {'dep': 'Ciencias Económico-Administrativas',
              'mat': [['ADM101', 'CON101', 'ADM103', 'TC102'], ['ECO201', 'ADM202', 'TC101', 'TC104']]},
    'ARQ01': {'dep': 'Diseño, Arte y Humanidades',
              'mat': [['ARQ101', 'ARQ102', 'ART101', 'TC103'], ['ARQ201', 'ARQ202', 'ARQ203', 'ING102']]},
    'CON01': {'dep': 'Ciencias Económico-Administrativas',
              'mat': [['CON101', 'ADM101', 'ADM103', 'TC102'], ['ECO201', 'ADM202', 'CON301', 'TC104'],
                      ['CON401', 'DER302', 'TC105']]},
    'DER02': {'dep': 'Ciencias Sociales',
              'mat': [['DER101', 'DER102', 'DER103', 'TC102'], ['DER201', 'DER202', 'DER203', 'TC101'],
                      ['DER301', 'DER302', 'ECO201', 'TC105']]},
    'DCV02': {'dep': 'Diseño, Arte y Humanidades',
              'mat': [['ART101', 'ART102', 'DCV103', 'TC102'], ['DCV201', 'DCV202', 'CINE102', 'TC101']]},
    'ENF01': {'dep': 'Ciencias de la Salud',
              'mat': [['SAL101', 'SAL102', 'ENF103', 'TC102'], ['SAL201', 'SAL202', 'ENF203', 'TC101']]},
    'FIS01': {'dep': 'Ciencias de la Salud',
              'mat': [['FIS101', 'FIS102', 'SAL101', 'TC102'], ['FIS201', 'PDEP101', 'SAL201']]},
    'IIND01': {'dep': 'Ingeniería y Ciencias Exactas',
               'mat': [['ING101', 'ING102', 'ING103', 'TC102'], ['ING201', 'ING202', 'ADM101'],
                       ['IIND301', 'IIND302', 'CON101']]},
    'MER01': {'dep': 'Ciencias Económico-Administrativas',
              'mat': [['MER101', 'ADM101', 'ECO201', 'TC102'], ['MER201', 'ADM202', 'TC104', 'DCV103']]},
    'NUT01': {'dep': 'Ciencias de la Salud',
              'mat': [['NUT101', 'NUT102', 'SAL101', 'TC102'], ['NUT201', 'SAL201', 'QFB101']]},
    'PSI02': {'dep': 'Ciencias Sociales',
              'mat': [['PSI101', 'PSI102', 'PSI103', 'TC102'], ['PSI201', 'PED102', 'TC101', 'TC104']]},
    'QFB01': {'dep': 'Ciencias de la Salud',
              'mat': [['QFB101', 'QFB102', 'QFB103', 'TC102'], ['QFB201', 'QFB202', 'QFB203', 'TC101']]},
    'TUR01': {'dep': 'Ciencias Económico-Administrativas',
              'mat': [['TUR101', 'TUR102', 'ADM101', 'TC102'], ['TUR201', 'TUR202', 'RI102']]}
}


def crear_conexion():
    """Crea y devuelve una conexión a la base de datos."""
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if conexion.is_connected():
            return conexion
    except Error as e:
        print(f"Error fatal al conectar a MySQL: {e}")
        sys.exit("Verifica tus credenciales en DB_CONFIG y que el servidor MySQL esté corriendo.")


def poblar_profesores_y_usuarios(conn, n):
    """Genera n profesores con sus correspondientes usuarios."""
    cursor = conn.cursor()
    print(f"\n--- Generando {n} Profesores ---")
    departamentos = list(set(v['dep'] for v in PLANES_DE_ESTUDIO.values()))

    for _ in range(n):
        nombre = fake.first_name()
        apellido = fake.last_name()
        username = f"{nombre[0].lower()}.{apellido.lower().replace(' ', '')}{random.randint(1, 99)}"
        email = f"{username}@{fake.domain_name()}"

        sql_usuario = "INSERT IGNORE INTO Usuarios (username, email, password_hash, rol) VALUES (%s, %s, %s, 'profesor')"
        cursor.execute(sql_usuario, (username, email, 'hashed_password_placeholder'))
        usuario_id = cursor.lastrowid

        if usuario_id > 0:  # Si el usuario fue insertado (no era duplicado)
            sql_profesor = "INSERT INTO Profesores (usuario_id, nombre, apellido, departamento) VALUES (%s, %s, %s, %s)"
            departamento = random.choice(departamentos)
            cursor.execute(sql_profesor, (usuario_id, nombre, apellido, departamento))

    conn.commit()
    cursor.close()
    print(f"¡Proceso de creación de profesores finalizado!")


def poblar_estudiantes_y_usuarios(conn, n):
    """Genera n estudiantes con sus correspondientes usuarios."""
    cursor = conn.cursor()
    print(f"\n--- Generando {n} Estudiantes ---")

    cursor.execute("SELECT id, duracion_semestres FROM Carreras")
    carreras_disponibles = cursor.fetchall()

    for i in range(n):
        nombre = fake.first_name()
        apellido = fake.last_name()
        username = f"{nombre.lower()}{i}{random.randint(1, 99)}"
        email = f"{username}@estudiantes.universidad.edu"
        matricula = f"A{random.randint(10000000, 99999999)}"
        carrera_id, duracion = random.choice(carreras_disponibles)
        semestre_actual = random.randint(1, duracion)

        sql_usuario = "INSERT IGNORE INTO Usuarios (username, email, password_hash, rol) VALUES (%s, %s, %s, 'estudiante')"
        cursor.execute(sql_usuario, (username, email, 'hashed_password_placeholder'))
        usuario_id = cursor.lastrowid

        if usuario_id > 0:
            sql_estudiante = """
            INSERT INTO Estudiantes (usuario_id, nombre, apellido, matricula, carrera_id, semestre_actual)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql_estudiante, (usuario_id, nombre, apellido, matricula, carrera_id, semestre_actual))

    conn.commit()
    cursor.close()
    print(f"¡Proceso de creación de estudiantes finalizado!")


def poblar_planes_de_estudio(conn):
    """Rellena la tabla MateriasPorCarrera usando el diccionario de planes."""
    cursor = conn.cursor()
    print("\n--- Poblando Planes de Estudio (MateriasPorCarrera) ---")

    cursor.execute("TRUNCATE TABLE MateriasPorCarrera")  # Limpiamos para evitar duplicados en re-ejecuciones

    query = """
    INSERT INTO MateriasPorCarrera (carrera_id, materia_id, semestre)
    VALUES ((SELECT id FROM Carreras WHERE codigo = %s), (SELECT id FROM Materias WHERE clave = %s), %s)
    """

    for codigo_carrera, data in PLANES_DE_ESTUDIO.items():
        for i, semestre_materias in enumerate(data['mat']):
            semestre = i + 1
            for clave_materia in semestre_materias:
                try:
                    cursor.execute(query, (codigo_carrera, clave_materia, semestre))
                except Error as e:
                    print(f"Advertencia: No se pudo insertar {clave_materia} en {codigo_carrera}. Error: {e}")

    conn.commit()
    cursor.close()
    print("¡Planes de estudio insertados!")


def poblar_horarios(conn):
    """Genera horarios realistas para las clases definidas."""
    cursor = conn.cursor()
    print("\n--- Generando Horarios ---")

    cursor.execute("TRUNCATE TABLE Horarios")

    cursor.execute("SELECT id, departamento FROM Profesores")
    profesores = cursor.fetchall()
    cursor.execute("SELECT id FROM Salones")
    salones = [s[0] for s in cursor.fetchall()]
    cursor.execute("""
        SELECT mpc.carrera_id, mpc.materia_id, mpc.semestre, c.codigo 
        FROM MateriasPorCarrera mpc JOIN Carreras c ON mpc.carrera_id = c.id
    """)
    clases_a_programar = cursor.fetchall()

    dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']
    horas_inicio = ['07:00:00', '09:00:00', '11:00:00', '13:00:00', '15:00:00', '17:00:00']

    sql = """
    INSERT INTO Horarios (dia_semana, hora_inicio, hora_fin, materia_id, profesor_id, salon_id, carrera_id, semestre, grupo, ciclo)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    count = 0
    for carrera_id, materia_id, semestre, cod_carrera in clases_a_programar:
        depto_carrera = PLANES_DE_ESTUDIO.get(cod_carrera, {}).get('dep')
        if not depto_carrera: continue

        profesores_aptos = [p[0] for p in profesores if p[1] == depto_carrera]
        if not profesores_aptos: profesores_aptos = [p[0] for p in profesores]  # Fallback a cualquier profesor

        for _ in range(random.randint(1, 2)):
            hora_i = random.choice(horas_inicio)
            hora_f = f"{int(hora_i[:2]) + 2:02d}:00:00"

            datos = (
                random.choice(dias), hora_i, hora_f, materia_id,
                random.choice(profesores_aptos), random.choice(salones),
                carrera_id, semestre, random.choice(['A', 'B']), '2025-2'
            )
            cursor.execute(sql, datos)
            count += 1

    conn.commit()
    cursor.close()
    print(f"¡{count} horarios generados con éxito!")


if __name__ == "__main__":
    conn = crear_conexion()

    # 1. Poblar Profesores (y sus usuarios) - se saltará duplicados
    poblar_profesores_y_usuarios(conn, NUM_PROFESORES)

    # 2. Poblar Estudiantes (y sus usuarios) - se saltará duplicados
    poblar_estudiantes_y_usuarios(conn, NUM_ESTUDIANTES)

    # 3. Poblar los planes de estudio (se limpia antes de insertar)
    poblar_planes_de_estudio(conn)

    # 4. Generar Horarios (se limpia antes de insertar)
    poblar_horarios(conn)

    print("\n\n✅ Proceso de población masiva finalizado.")
    conn.close()
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

ESTADOS_VALIDOS = ["Recibido", "Revisado", "En proceso", "Solucionado"]
PRIORIDADES_VALIDAS = ["Baja", "Media", "Alta"]
ROLES_VALIDOS = ["Solicitante", "Tecnico", "Administrador"]


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "mesa_ayuda_ramon_copaja"),
    )


@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({"estado": "ok", "servicio": "Mesa de Ayuda Ramón Copaja", "bd": "conectada"}), 200
    except mysql.connector.Error as err:
        return jsonify({"estado": "degradado", "error_bd": err.msg}), 500


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    usuario_login = str(data.get("usuario_login", "")).strip()
    clave = str(data.get("clave", "")).strip()

    if not usuario_login or not clave:
        return jsonify({"error": "Ingrese usuario y contraseña"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, alias, usuario_login, rol, area FROM usuarios WHERE usuario_login = %s AND clave = %s",
            (usuario_login, clave),
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user:
            return jsonify({"error": "Credenciales incorrectas"}), 401
        return jsonify({"mensaje": "Acceso concedido", "usuario": user}), 200
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error en base de datos: {err.msg}"}), 500


@app.route("/api/categorias", methods=["GET"])
def listar_categorias():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre, descripcion FROM categorias ORDER BY id ASC")
        datos = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(datos), 200
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error al consultar categorías: {err.msg}"}), 500


@app.route("/api/tickets", methods=["GET"])
def listar_tickets():
    estado = (request.args.get("estado") or "").strip()
    categoria = (request.args.get("categoria") or "").strip()
    busqueda = (request.args.get("q") or "").strip()
    rol = (request.args.get("rol") or "").strip()
    usuario_id = (request.args.get("usuario_id") or "").strip()

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        sql = """
            SELECT t.id, t.codigo, t.titulo, t.descripcion,
                   t.categoria_id, c.nombre AS categoria,
                   t.prioridad, t.estado, t.tecnico_asignado,
                   u.alias AS solicitante_alias, t.area_ubicacion,
                   DATE_FORMAT(t.creado_en, '%Y-%m-%d %H:%i') AS creado_en
            FROM tickets t
            INNER JOIN categorias c ON t.categoria_id = c.id
            INNER JOIN usuarios u ON t.solicitante_id = u.id
            WHERE 1=1
        """
        params = []

        if rol == "Solicitante" and usuario_id.isdigit():
            sql += " AND t.solicitante_id = %s"
            params.append(int(usuario_id))

        if estado in ESTADOS_VALIDOS:
            sql += " AND t.estado = %s"
            params.append(estado)

        if categoria.isdigit():
            sql += " AND t.categoria_id = %s"
            params.append(int(categoria))

        if busqueda:
            sql += " AND (t.codigo LIKE %s OR t.titulo LIKE %s OR t.area_ubicacion LIKE %s)"
            patron = f"%{busqueda}%"
            params.extend([patron, patron, patron])

        sql += " ORDER BY t.id DESC"
        cursor.execute(sql, params)
        tickets = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(tickets), 200
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error al listar tickets: {err.msg}"}), 500


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def obtener_ticket(ticket_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT t.id, t.codigo, t.titulo, t.descripcion,
                   t.categoria_id, c.nombre AS categoria,
                   t.prioridad, t.estado, t.tecnico_asignado,
                   u.alias AS solicitante_alias, t.area_ubicacion,
                   DATE_FORMAT(t.creado_en, '%Y-%m-%d %H:%i') AS creado_en
            FROM tickets t
            INNER JOIN categorias c ON t.categoria_id = c.id
            INNER JOIN usuarios u ON t.solicitante_id = u.id
            WHERE t.id = %s
            """,
            (ticket_id,),
        )
        ticket = cursor.fetchone()
        if not ticket:
            cursor.close()
            conn.close()
            return jsonify({"error": "Ticket no encontrado"}), 404

        cursor.execute(
            """
            SELECT estado_anterior, estado_nuevo, nota_seguimiento, responsable_alias,
                   DATE_FORMAT(registrado_en, '%Y-%m-%d %H:%i') AS registrado_en
            FROM ticket_historial
            WHERE ticket_id = %s
            ORDER BY id ASC
            """,
            (ticket_id,),
        )
        ticket["historial"] = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(ticket), 200
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error al consultar ticket: {err.msg}"}), 500


@app.route("/api/tickets", methods=["POST"])
def crear_ticket():
    data = request.get_json(silent=True) or {}
    obligatorios = ["titulo", "descripcion", "categoria_id", "prioridad", "solicitante_id", "area_ubicacion"]

    for campo in obligatorios:
        if not str(data.get(campo, "")).strip():
            return jsonify({"error": f"El campo '{campo}' es obligatorio"}), 400

    prioridad = str(data["prioridad"]).strip()
    if prioridad not in PRIORIDADES_VALIDAS:
        return jsonify({"error": "Prioridad no válida"}), 400

    try:
        categoria_id = int(data["categoria_id"])
        solicitante_id = int(data["solicitante_id"])
    except (ValueError, TypeError):
        return jsonify({"error": "IDs inválidos"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT alias FROM usuarios WHERE id = %s", (solicitante_id,))
        solicitante = cursor.fetchone()
        if not solicitante:
            cursor.close()
            conn.close()
            return jsonify({"error": "Usuario solicitante no válido"}), 400

        cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 AS siguiente FROM tickets")
        siguiente = cursor.fetchone()["siguiente"]
        codigo = f"RC-{siguiente:04d}"

        cursor.execute(
            """
            INSERT INTO tickets (codigo, titulo, descripcion, categoria_id, prioridad, estado, solicitante_id, area_ubicacion)
            VALUES (%s, %s, %s, %s, %s, 'Recibido', %s, %s)
            """,
            (
                codigo,
                data["titulo"].strip(),
                data["descripcion"].strip(),
                categoria_id,
                prioridad,
                solicitante_id,
                data["area_ubicacion"].strip(),
            ),
        )
        nuevo_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO ticket_historial (ticket_id, estado_anterior, estado_nuevo, nota_seguimiento, responsable_alias)
            VALUES (%s, NULL, 'Recibido', 'Ticket registrado y recibido en Mesa de Ayuda.', %s)
            """,
            (nuevo_id, solicitante["alias"]),
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Ticket registrado como Recibido", "id": nuevo_id, "codigo": codigo}), 201
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error al guardar ticket: {err.msg}"}), 500


@app.route("/api/tickets/<int:ticket_id>/estado", methods=["PATCH"])
def actualizar_estado(ticket_id):
    data = request.get_json(silent=True) or {}
    nuevo_estado = str(data.get("estado", "")).strip()
    rol = str(data.get("rol", "")).strip()
    responsable_alias = str(data.get("responsable_alias", "Personal TI")).strip()
    nota = str(data.get("nota_seguimiento", "")).strip() or f"Ticket marcado como {nuevo_estado}."

    if rol not in ["Tecnico", "Administrador"]:
        return jsonify({"error": "Permiso denegado: solo Técnico o Administrador pueden cambiar el estado"}), 403

    if nuevo_estado not in ESTADOS_VALIDOS:
        return jsonify({"error": "Estado no válido"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT estado FROM tickets WHERE id = %s", (ticket_id,))
        actual = cursor.fetchone()
        if not actual:
            cursor.close()
            conn.close()
            return jsonify({"error": "Ticket no encontrado"}), 404

        estado_anterior = actual["estado"]
        cursor.execute(
            "UPDATE tickets SET estado = %s, tecnico_asignado = %s WHERE id = %s",
            (nuevo_estado, responsable_alias, ticket_id),
        )
        cursor.execute(
            """
            INSERT INTO ticket_historial (ticket_id, estado_anterior, estado_nuevo, nota_seguimiento, responsable_alias)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (ticket_id, estado_anterior, nuevo_estado, nota, responsable_alias),
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": f"Estado actualizado a {nuevo_estado}", "id": ticket_id, "estado": nuevo_estado}), 200
    except mysql.connector.Error as err:
        return jsonify({"error": f"Error al actualizar estado: {err.msg}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
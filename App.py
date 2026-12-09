import os
import hmac
from datetime import timedelta
from dotenv import load_dotenv
from flask import Flask, jsonify, request, render_template
from flask_mysqldb import MySQL
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required
)

load_dotenv(override=True)

app = Flask(__name__)

app.config['MYSQL_HOST'] = os.environ['DB_HOST']
app.config['MYSQL_USER'] = os.environ['DB_USER']
app.config['MYSQL_PASSWORD'] = os.environ['DB_PASSWORD']
app.config['MYSQL_DB'] = os.environ['DB_NAME']
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

app.config['JWT_SECRET_KEY'] = os.environ['JWT_SECRET']
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=2)

mysql = MySQL(app)
jwt = JWTManager(app)


@app.route('/')
def inicio():
    return render_template('index.html')


# LOGIN Y GENERACION DE TOKEN
@app.route('/api/login', methods=['POST'])
def login():
    datos = request.get_json(silent=True) or {}

    usuario = datos.get('usuario', '')
    password = datos.get('password', '')

    admin_user = os.environ['ADMIN_USER']
    admin_password = os.environ['ADMIN_PASSWORD']

    if (
    hmac.compare_digest(str(usuario).encode('utf-8'), admin_user.encode('utf-8'))
    and hmac.compare_digest(str(password).encode('utf-8'), admin_password.encode('utf-8'))
):
        token = create_access_token(identity=admin_user)

        return jsonify({
            "mensaje": "Inicio de sesion exitoso",
            "token": token
        }), 200

    return jsonify({
        "error": "Credenciales incorrectas"
    }), 401


# LISTAR TODOS LOS CLIENTES
@app.route('/api/clientes', methods=['GET'])
def listar_clientes():
    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM clientes ORDER BY id")

    clientes = cursor.fetchall()
    cursor.close()

    return jsonify(clientes), 200


# BUSCAR UN CLIENTE POR ID
@app.route('/api/clientes/<int:id>', methods=['GET'])
def buscar_cliente(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM clientes WHERE id = %s",
        (id,)
    )

    cliente = cursor.fetchone()
    cursor.close()

    if cliente is None:
        return jsonify({"error": "Cliente no encontrado"}), 404

    return jsonify(cliente), 200


# REGISTRAR CLIENTE
@app.route('/api/clientes', methods=['POST'])
@jwt_required()
def registrar_cliente():
    datos = request.get_json(silent=True) or {}

    nombre = datos.get('nombre')
    telefono = datos.get('telefono')
    direccion = datos.get('direccion')

    if not nombre or not telefono or not direccion:
        return jsonify({
            "error": "Todos los campos son obligatorios"
        }), 400

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        INSERT INTO clientes (nombre, telefono, direccion)
        VALUES (%s, %s, %s)
        """,
        (nombre, telefono, direccion)
    )

    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()

    return jsonify({
        "mensaje": "Cliente registrado correctamente",
        "id": nuevo_id
    }), 201


# MODIFICAR CLIENTE
@app.route('/api/clientes/<int:id>', methods=['PUT'])
@jwt_required()
def modificar_cliente(id):
    datos = request.get_json(silent=True) or {}

    nombre = datos.get('nombre')
    telefono = datos.get('telefono')
    direccion = datos.get('direccion')

    if not nombre or not telefono or not direccion:
        return jsonify({
            "error": "Todos los campos son obligatorios"
        }), 400

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM clientes WHERE id = %s",
        (id,)
    )

    cliente = cursor.fetchone()

    if cliente is None:
        cursor.close()
        return jsonify({"error": "Cliente no encontrado"}), 404

    cursor.execute(
        """
        UPDATE clientes
        SET nombre = %s, telefono = %s, direccion = %s
        WHERE id = %s
        """,
        (nombre, telefono, direccion, id)
    )

    mysql.connection.commit()
    cursor.close()

    return jsonify({
        "mensaje": "Cliente actualizado correctamente"
    }), 200


# ELIMINAR CLIENTE
@app.route('/api/clientes/<int:id>', methods=['DELETE'])
@jwt_required()
def eliminar_cliente(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM clientes WHERE id = %s",
        (id,)
    )

    cliente = cursor.fetchone()

    if cliente is None:
        cursor.close()
        return jsonify({"error": "Cliente no encontrado"}), 404

    try:
        cursor.execute(
            "DELETE FROM clientes WHERE id = %s",
            (id,)
        )

        mysql.connection.commit()

    except Exception:
        mysql.connection.rollback()
        cursor.close()

        return jsonify({
            "error": "No se puede eliminar el cliente porque tiene órdenes asociadas"
        }), 409

    cursor.close()

    return jsonify({
        "mensaje": "Cliente eliminado correctamente"
    }), 200

# LISTAR TODOS LOS SERVICIOS
@app.route('/api/servicios', methods=['GET'])
def listar_servicios():
    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM servicios ORDER BY id")

    servicios = cursor.fetchall()
    cursor.close()

    return jsonify(servicios), 200


# BUSCAR UN SERVICIO POR ID
@app.route('/api/servicios/<int:id>', methods=['GET'])
def buscar_servicio(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM servicios WHERE id = %s",
        (id,)
    )

    servicio = cursor.fetchone()
    cursor.close()

    if servicio is None:
        return jsonify({"error": "Servicio no encontrado"}), 404

    return jsonify(servicio), 200


# REGISTRAR SERVICIO
@app.route('/api/servicios', methods=['POST'])
@jwt_required()
def registrar_servicio():
    datos = request.get_json(silent=True) or {}

    nombre = datos.get('nombre_servicio')
    precio = datos.get('precio')

    if not nombre or precio is None:
        return jsonify({"error": "Todos los campos son obligatorios"}), 400

    try:
        precio = float(precio)
        if precio < 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "El precio debe ser un número positivo"}), 400

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        INSERT INTO servicios (nombre_servicio, precio)
        VALUES (%s, %s)
        """,
        (nombre, precio)
    )

    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()

    return jsonify({
        "mensaje": "Servicio registrado correctamente",
        "id": nuevo_id
    }), 201


# MODIFICAR SERVICIO
@app.route('/api/servicios/<int:id>', methods=['PUT'])
@jwt_required()
def modificar_servicio(id):
    datos = request.get_json(silent=True) or {}

    nombre = datos.get('nombre_servicio')
    precio = datos.get('precio')

    if not nombre or precio is None:
        return jsonify({"error": "Todos los campos son obligatorios"}), 400

    try:
        precio = float(precio)
        if precio < 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "El precio debe ser un número positivo"}), 400

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM servicios WHERE id = %s",
        (id,)
    )

    servicio = cursor.fetchone()

    if servicio is None:
        cursor.close()
        return jsonify({"error": "Servicio no encontrado"}), 404

    cursor.execute(
        """
        UPDATE servicios
        SET nombre_servicio = %s, precio = %s
        WHERE id = %s
        """,
        (nombre, precio, id)
    )

    mysql.connection.commit()
    cursor.close()

    return jsonify({
        "mensaje": "Servicio actualizado correctamente"
    }), 200


# ELIMINAR SERVICIO
@app.route('/api/servicios/<int:id>', methods=['DELETE'])
@jwt_required()
def eliminar_servicio(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM servicios WHERE id = %s",
        (id,)
    )

    servicio = cursor.fetchone()

    if servicio is None:
        cursor.close()
        return jsonify({"error": "Servicio no encontrado"}), 404

    try:
        cursor.execute(
            "DELETE FROM servicios WHERE id = %s",
            (id,)
        )

        mysql.connection.commit()

    except Exception:
        mysql.connection.rollback()
        cursor.close()

        return jsonify({
            "error": "No se puede eliminar el servicio porque está asociado a una orden"
        }), 409

    cursor.close()

    return jsonify({
        "mensaje": "Servicio eliminado correctamente"
    }), 200

# LISTAR TODAS LAS ORDENES
@app.route('/api/ordenes', methods=['GET'])
def listar_ordenes():
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT o.id, o.cliente_id, c.nombre AS cliente,
               o.fecha_recepcion, o.fecha_entrega,
               o.estado, o.total,
               COUNT(d.id) AS cantidad_detalles
        FROM ordenes o
        INNER JOIN clientes c ON o.cliente_id = c.id
        LEFT JOIN detalle_orden d ON o.id = d.orden_id
        GROUP BY o.id
        ORDER BY o.id DESC
    """)

    ordenes = cursor.fetchall()
    cursor.close()

    return jsonify(ordenes), 200


# BUSCAR UNA ORDEN CON SUS DETALLES
@app.route('/api/ordenes/<int:id>', methods=['GET'])
def buscar_orden(id):
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT o.*, c.nombre AS cliente
        FROM ordenes o
        INNER JOIN clientes c ON o.cliente_id = c.id
        WHERE o.id = %s
    """, (id,))

    orden = cursor.fetchone()

    if orden is None:
        cursor.close()
        return jsonify({"error": "Orden no encontrada"}), 404

    cursor.execute("""
        SELECT d.id, d.prenda, d.cantidad, d.subtotal,
               s.id AS servicio_id, s.nombre_servicio, s.precio
        FROM detalle_orden d
        INNER JOIN servicios s ON d.servicio_id = s.id
        WHERE d.orden_id = %s
    """, (id,))

    detalles = cursor.fetchall()
    cursor.close()

    orden["detalles"] = detalles

    return jsonify(orden), 200


# REGISTRAR UNA ORDEN
@app.route('/api/ordenes', methods=['POST'])
@jwt_required()
def registrar_orden():
    datos = request.get_json(silent=True) or {}

    cliente_id = datos.get('cliente_id')
    detalles = datos.get('detalles')

    if not cliente_id or not isinstance(detalles, list) or len(detalles) == 0:
        return jsonify({
            "error": "Debe indicar un cliente y al menos un detalle"
        }), 400

    cursor = mysql.connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM clientes WHERE id = %s",
            (cliente_id,)
        )

        if cursor.fetchone() is None:
            cursor.close()
            return jsonify({"error": "Cliente no encontrado"}), 404

        total = 0

        cursor.execute("""
            INSERT INTO ordenes (cliente_id, fecha_recepcion, estado, total)
            VALUES (%s, NOW(), 'recibida', 0)
        """, (cliente_id,))

        orden_id = cursor.lastrowid

        for detalle in detalles:
            servicio_id = detalle.get('servicio_id')
            prenda = detalle.get('prenda')
            cantidad = detalle.get('cantidad')

            if not servicio_id or not prenda or not cantidad:
                raise ValueError("Los datos de cada detalle son obligatorios")

            cantidad = int(cantidad)

            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor que cero")

            cursor.execute(
                "SELECT precio FROM servicios WHERE id = %s",
                (servicio_id,)
            )

            servicio = cursor.fetchone()

            if servicio is None:
                raise ValueError("Uno de los servicios no existe")

            precio = float(servicio['precio'])
            subtotal = precio * cantidad
            total += subtotal

            cursor.execute("""
                INSERT INTO detalle_orden
                (orden_id, servicio_id, prenda, cantidad, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """, (orden_id, servicio_id, prenda, cantidad, subtotal))

        cursor.execute(
            "UPDATE ordenes SET total = %s WHERE id = %s",
            (total, orden_id)
        )

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "mensaje": "Orden registrada correctamente",
            "id": orden_id,
            "total": total
        }), 201

    except ValueError as error:
        mysql.connection.rollback()
        cursor.close()
        return jsonify({"error": str(error)}), 400

    except Exception:
        mysql.connection.rollback()
        cursor.close()
        return jsonify({"error": "No se pudo registrar la orden"}), 500


# ACTUALIZAR ESTADO DE UNA ORDEN
@app.route('/api/ordenes/<int:id>', methods=['PUT'])
@jwt_required()
def modificar_orden(id):
    datos = request.get_json(silent=True) or {}
    estado = datos.get('estado')

    estados_validos = ['recibida', 'en lavado', 'lista', 'entregada']

    if estado not in estados_validos:
        return jsonify({
            "error": "Estado no válido"
        }), 400

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM ordenes WHERE id = %s",
        (id,)
    )

    orden = cursor.fetchone()

    if orden is None:
        cursor.close()
        return jsonify({"error": "Orden no encontrada"}), 404

    if estado == 'entregada':
        cursor.execute("""
            UPDATE ordenes
            SET estado = %s, fecha_entrega = NOW()
            WHERE id = %s
        """, (estado, id))
    else:
        cursor.execute("""
            UPDATE ordenes
            SET estado = %s, fecha_entrega = NULL
            WHERE id = %s
        """, (estado, id))

    mysql.connection.commit()
    cursor.close()

    return jsonify({
        "mensaje": "Estado de la orden actualizado correctamente"
    }), 200


# ELIMINAR UNA ORDEN
@app.route('/api/ordenes/<int:id>', methods=['DELETE'])
@jwt_required()
def eliminar_orden(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT id FROM ordenes WHERE id = %s",
        (id,)
    )

    orden = cursor.fetchone()

    if orden is None:
        cursor.close()
        return jsonify({"error": "Orden no encontrada"}), 404

    cursor.execute(
        "DELETE FROM ordenes WHERE id = %s",
        (id,)
    )

    mysql.connection.commit()
    cursor.close()

    return jsonify({
        "mensaje": "Orden eliminada correctamente"
    }), 200


# REPORTE DE ORDENES PENDIENTES
@app.route('/api/reportes/pendientes', methods=['GET'])
def reporte_pendientes():
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT o.id, c.nombre AS cliente,
               o.fecha_recepcion, o.estado, o.total
        FROM ordenes o
        INNER JOIN clientes c ON o.cliente_id = c.id
        WHERE o.estado != 'entregada'
        ORDER BY o.fecha_recepcion DESC
    """)

    resultado = cursor.fetchall()
    cursor.close()

    return jsonify(resultado), 200


# REPORTE DE INGRESOS
@app.route('/api/reportes/ingresos', methods=['GET'])
def reporte_ingresos():
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_ordenes,
            SUM(CASE WHEN estado = 'entregada' THEN total ELSE 0 END)
            AS ingresos,
            SUM(CASE WHEN estado != 'entregada' THEN total ELSE 0 END)
            AS pendiente_cobro
        FROM ordenes
    """)

    resultado = cursor.fetchone()
    cursor.close()

    return jsonify(resultado), 200


# REPORTE DE SERVICIOS MAS SOLICITADOS
@app.route('/api/reportes/servicios', methods=['GET'])
def reporte_servicios():
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT s.id, s.nombre_servicio,
               SUM(d.cantidad) AS cantidad_solicitada,
               COUNT(d.id) AS veces_solicitado,
               SUM(d.subtotal) AS ingresos
        FROM servicios s
        INNER JOIN detalle_orden d ON s.id = d.servicio_id
        GROUP BY s.id, s.nombre_servicio
        ORDER BY cantidad_solicitada DESC
    """)

    resultado = cursor.fetchall()
    cursor.close()

    return jsonify(resultado), 200

if __name__ == '__main__':
    app.run(debug=True)
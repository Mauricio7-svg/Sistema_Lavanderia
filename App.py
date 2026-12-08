import os
import hmac
from datetime import timedelta
from dotenv import load_dotenv
from flask import Flask, jsonify, request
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
    return jsonify({
        "mensaje": "API Lavanderia funcionando"
    })


# LOGIN Y GENERACION DE TOKEN
@app.route('/api/login', methods=['POST'])
def login():
    datos = request.get_json(silent=True) or {}

    usuario = datos.get('usuario', '')
    password = datos.get('password', '')

    admin_user = os.environ['ADMIN_USER']
    admin_password = os.environ['ADMIN_PASSWORD']

    if (
        hmac.compare_digest(str(usuario), admin_user)
        and hmac.compare_digest(str(password), admin_password)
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


if __name__ == '__main__':
    app.run(debug=True)
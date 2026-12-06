import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_mysqldb import MySQL
from flask_jwt_extended import JWTManager

load_dotenv(override=True)

app = Flask(__name__)

# Conexion a la BD
app.config['MYSQL_HOST'] = os.environ['DB_HOST']
app.config['MYSQL_USER'] = os.environ['DB_USER']
app.config['MYSQL_PASSWORD'] = os.environ['DB_PASSWORD']
app.config['MYSQL_DB'] = os.environ['DB_NAME']
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
app.config['JWT_SECRET_KEY'] = os.environ['JWT_SECRET']

mysql = MySQL(app)
jwt = JWTManager(app)


@app.route('/')
def inicio():
    return jsonify({"mensaje": "API Lavanderia funcionando"})


# Ruta temporal para probar la conexion con la BD
@app.route('/api/prueba-bd')
def prueba_bd():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    cursor.close()
    return jsonify(clientes)


if __name__ == '__main__':
    app.run(debug=True)
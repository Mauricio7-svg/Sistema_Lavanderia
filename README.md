# Sistema de Gestión de Prendas en una Lavandería

Aplicación web desarrollada con **Flask** (API REST), **MariaDB / MySQL** (XAMPP / phpMyAdmin) y **HTML, Bootstrap y JavaScript** para administrar clientes, servicios, órdenes de lavado, cálculos automáticos, estados y reportes, con autenticación mediante **JWT**.

## Estructura del proyecto
- `App.py`: aplicación Flask, rutas de la API REST y lógica del sistema.
- `database/gestion_de_prendas.sql`: respaldo de estructura y datos de la base de datos `gestion_de_prendas`.
- `static/`: archivos JavaScript (`app.js`) y estilos (`style.css`).
- `templates/`: plantillas HTML (`index.html`).
- `.env.example`: plantilla de variables de entorno (configurar en `.env`, sin subir secretos a Git).
- `requirements.txt`: dependencias de Python.

## Instalación y ejecución local
1. Iniciar **Apache** y **MySQL** en **XAMPP**.
2. Abrir **phpMyAdmin**, crear la base de datos `gestion_de_prendas` e importar `database/gestion_de_prendas.sql`.
3. Crear el archivo `.env` a partir de `.env.example` con las credenciales de base de datos, administrador y clave JWT.
4. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecutar el servidor:
   ```bash
   python App.py
   ```
6. Abrir en el navegador: http://127.0.0.1:5000

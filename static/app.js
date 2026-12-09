let tokenJWT = "";

async function peticion(url, metodo = "GET", datos = null) {
    const opciones = {
        method: metodo,
        headers: {}
    };

    if (datos !== null) {
        opciones.headers["Content-Type"] = "application/json";
        opciones.body = JSON.stringify(datos);
    }

    if (["POST", "PUT", "DELETE"].includes(metodo) && url !== "/api/login") {
        opciones.headers["Authorization"] = `Bearer ${tokenJWT}`;
    }

    const respuesta = await fetch(url, opciones);
    const resultado = await respuesta.json();

    if (!respuesta.ok) {
        throw new Error(resultado.error || "Ocurrió un error");
    }

    return resultado;
}


// INICIAR SESION
async function iniciarSesion() {
    const usuario = document.getElementById("usuario").value;
    const password = document.getElementById("password").value;
    const estado = document.getElementById("estadoLogin");

    try {
        const data = await peticion("/api/login", "POST", {
            usuario,
            password
        });

        tokenJWT = data.token;

        estado.textContent = "Sesión iniciada correctamente";
        document.getElementById("pantallaLogin").classList.add("d-none");
        document.getElementById("panelSistema").classList.remove("d-none");

        await cargarTodo();

    } catch (error) {
        estado.textContent = error.message;
    }
}


// CERRAR SESION
function cerrarSesion() {
    tokenJWT = "";
    document.getElementById("panelSistema").classList.add("d-none");
    document.getElementById("pantallaLogin").classList.remove("d-none");
    document.getElementById("estadoLogin").textContent = "Sesión cerrada";
}


// CARGAR TODOS LOS DATOS
async function cargarTodo() {
    await cargarClientes();
    await cargarServicios();
    await cargarOrdenes();
    await cargarReportes();
}


// CLIENTES
async function cargarClientes() {
    const cuerpo = document.getElementById("cuerpoClientes");

    try {
        const clientes = await peticion("/api/clientes");

        cuerpo.innerHTML = "";

        clientes.forEach(c => {
            const fila = document.createElement("tr");

            fila.innerHTML = `
                <td>${c.id}</td>
                <td>${c.nombre}</td>
                <td>${c.telefono}</td>
                <td>${c.direccion}</td>
                <td>
                    <button class="btn btn-warning btn-sm" onclick="editarCliente(${c.id})">Editar</button>
                    <button class="btn btn-danger btn-sm" onclick="eliminarCliente(${c.id})">Eliminar</button>
                </td>
            `;

            cuerpo.appendChild(fila);
        });

        document.getElementById("totalClientes").textContent = clientes.length;

        const selector = document.getElementById("ordenCliente");
        selector.innerHTML = '<option value="">Seleccionar cliente</option>';

        clientes.forEach(c => {
            selector.innerHTML += `<option value="${c.id}">${c.nombre}</option>`;
        });

    } catch (error) {
        alert(error.message);
    }
}


async function guardarCliente() {
    const datos = {
        nombre: document.getElementById("clienteNombre").value,
        telefono: document.getElementById("clienteTelefono").value,
        direccion: document.getElementById("clienteDireccion").value
    };

    try {
        await peticion("/api/clientes", "POST", datos);

        alert("Cliente registrado correctamente");

        document.getElementById("clienteNombre").value = "";
        document.getElementById("clienteTelefono").value = "";
        document.getElementById("clienteDireccion").value = "";

        await cargarClientes();

    } catch (error) {
        alert(error.message);
    }
}


async function editarCliente(id) {
    const nombre = prompt("Nuevo nombre:");
    if (nombre === null || !nombre.trim()) return;

    const telefono = prompt("Nuevo teléfono:");
    if (telefono === null || !telefono.trim()) return;

    const direccion = prompt("Nueva dirección:");
    if (direccion === null || !direccion.trim()) return;

    try {
        await peticion(`/api/clientes/${id}`, "PUT", {
            nombre,
            telefono,
            direccion
        });

        alert("Cliente actualizado correctamente");
        await cargarClientes();

    } catch (error) {
        alert(error.message);
    }
}


async function eliminarCliente(id) {
    if (!confirm("¿Deseas eliminar este cliente?")) return;

    try {
        await peticion(`/api/clientes/${id}`, "DELETE");
        alert("Cliente eliminado correctamente");
        await cargarClientes();

    } catch (error) {
        alert(error.message);
    }
}


// SERVICIOS
async function cargarServicios() {
    const cuerpo = document.getElementById("cuerpoServicios");

    try {
        const servicios = await peticion("/api/servicios");

        cuerpo.innerHTML = "";

        servicios.forEach(s => {
            const fila = document.createElement("tr");

            fila.innerHTML = `
                <td>${s.id}</td>
                <td>${s.nombre_servicio}</td>
                <td>${s.precio} Bs.</td>
                <td>
                    <button class="btn btn-warning btn-sm" onclick="editarServicio(${s.id})">Editar</button>
                    <button class="btn btn-danger btn-sm" onclick="eliminarServicio(${s.id})">Eliminar</button>
                </td>
            `;

            cuerpo.appendChild(fila);
        });

        const selectores = document.querySelectorAll(".servicioDetalle");

        selectores.forEach(selector => {
            selector.innerHTML = '<option value="">Seleccionar servicio</option>';

            servicios.forEach(s => {
                selector.innerHTML += `<option value="${s.id}">${s.nombre_servicio} - ${s.precio} Bs.</option>`;
            });
        });

    } catch (error) {
        alert(error.message);
    }
}


async function guardarServicio() {
    const nombre_servicio = document.getElementById("servicioNombre").value;
    const precio = document.getElementById("servicioPrecio").value;

    try {
        await peticion("/api/servicios", "POST", {
            nombre_servicio,
            precio
        });

        alert("Servicio registrado correctamente");

        document.getElementById("servicioNombre").value = "";
        document.getElementById("servicioPrecio").value = "";

        await cargarServicios();

    } catch (error) {
        alert(error.message);
    }
}


async function editarServicio(id) {
    const nombre_servicio = prompt("Nuevo nombre del servicio:");
    if (nombre_servicio === null || !nombre_servicio.trim()) return;

    const precio = prompt("Nuevo precio:");
    if (precio === null || precio.trim() === "") return;

    try {
        await peticion(`/api/servicios/${id}`, "PUT", {
            nombre_servicio,
            precio
        });

        alert("Servicio actualizado correctamente");
        await cargarServicios();

    } catch (error) {
        alert(error.message);
    }
}


async function eliminarServicio(id) {
    if (!confirm("¿Deseas eliminar este servicio?")) return;

    try {
        await peticion(`/api/servicios/${id}`, "DELETE");
        alert("Servicio eliminado correctamente");
        await cargarServicios();

    } catch (error) {
        alert(error.message);
    }
}


// AGREGAR DETALLES A UNA ORDEN
function agregarDetalle() {
    const contenedor = document.getElementById("detallesOrden");
    const original = contenedor.querySelector(".detalle");
    const nuevo = original.cloneNode(true);

    nuevo.querySelector(".prenda").value = "";
    nuevo.querySelector(".cantidad").value = 1;

    contenedor.appendChild(nuevo);
    cargarServicios();
}


// REGISTRAR ORDEN
async function guardarOrden() {
    const cliente_id = document.getElementById("ordenCliente").value;
    const filas = document.querySelectorAll(".detalle");

    const detalles = [];

    filas.forEach(fila => {
        detalles.push({
            prenda: fila.querySelector(".prenda").value,
            servicio_id: fila.querySelector(".servicioDetalle").value,
            cantidad: fila.querySelector(".cantidad").value
        });
    });

    try {
        const resultado = await peticion("/api/ordenes", "POST", {
            cliente_id,
            detalles
        });

        alert(`Orden registrada. Total: ${resultado.total} Bs.`);

        document.getElementById("ordenCliente").value = "";

        const contenedor = document.getElementById("detallesOrden");
        const filasDetalle = contenedor.querySelectorAll(".detalle");

        filasDetalle.forEach((fila, indice) => {
            if (indice > 0) fila.remove();
        });

        const primera = contenedor.querySelector(".detalle");
        primera.querySelector(".prenda").value = "";
        primera.querySelector(".cantidad").value = 1;

        await cargarOrdenes();
        await cargarReportes();

    } catch (error) {
        alert(error.message);
    }
}


// LISTAR ORDENES
async function cargarOrdenes() {
    const cuerpo = document.getElementById("cuerpoOrdenes");

    try {
        const ordenes = await peticion("/api/ordenes");

        cuerpo.innerHTML = "";

        ordenes.forEach(o => {
            const fila = document.createElement("tr");

            fila.innerHTML = `
                <td>${o.id}</td>
                <td>${o.cliente}</td>
                <td>${o.fecha_recepcion}</td>
                <td>
                    <select class="form-select form-select-sm" onchange="cambiarEstado(${o.id}, this.value)">
                        <option value="recibida" ${o.estado === "recibida" ? "selected" : ""}>Recibida</option>
                        <option value="en lavado" ${o.estado === "en lavado" ? "selected" : ""}>En lavado</option>
                        <option value="lista" ${o.estado === "lista" ? "selected" : ""}>Lista</option>
                        <option value="entregada" ${o.estado === "entregada" ? "selected" : ""}>Entregada</option>
                    </select>
                </td>
                <td>${o.total} Bs.</td>
                <td>
                    <button class="btn btn-info btn-sm" onclick="verOrden(${o.id})">Ver</button>
                    <button class="btn btn-danger btn-sm" onclick="eliminarOrden(${o.id})">Eliminar</button>
                </td>
            `;

            cuerpo.appendChild(fila);
        });

        document.getElementById("totalOrdenes").textContent = ordenes.length;

    } catch (error) {
        alert(error.message);
    }
}


// CAMBIAR ESTADO
async function cambiarEstado(id, estado) {
    try {
        await peticion(`/api/ordenes/${id}`, "PUT", { estado });

        alert("Estado actualizado correctamente");

        await cargarOrdenes();
        await cargarReportes();

    } catch (error) {
        alert(error.message);
    }
}


// VER DETALLE DE ORDEN
async function verOrden(id) {
    try {
        const orden = await peticion(`/api/ordenes/${id}`);

        let mensaje = `Orden: ${orden.id}\nCliente: ${orden.cliente}\nEstado: ${orden.estado}\nTotal: ${orden.total} Bs.\n\n`;

        orden.detalles.forEach(d => {
            mensaje += `${d.prenda} - ${d.nombre_servicio} - Cantidad: ${d.cantidad} - Subtotal: ${d.subtotal} Bs.\n`;
        });

        alert(mensaje);

    } catch (error) {
        alert(error.message);
    }
}


// ELIMINAR ORDEN
async function eliminarOrden(id) {
    if (!confirm("¿Deseas eliminar esta orden?")) return;

    try {
        await peticion(`/api/ordenes/${id}`, "DELETE");

        alert("Orden eliminada correctamente");

        await cargarOrdenes();
        await cargarReportes();

    } catch (error) {
        alert(error.message);
    }
}


// REPORTES
async function cargarReportes() {
    try {
        const pendientes = await peticion("/api/reportes/pendientes");
        const ingresos = await peticion("/api/reportes/ingresos");
        const servicios = await peticion("/api/reportes/servicios");

        document.getElementById("reportePendientes").innerHTML = `
            <p>Órdenes pendientes: <strong>${pendientes.length}</strong></p>
            <p>${pendientes.map(o => `Orden #${o.id} - ${o.cliente} - ${o.estado} - ${o.total} Bs.`).join("<br>")}</p>
        `;

        document.getElementById("reporteIngresos").innerHTML = `
            <p>Total de órdenes: <strong>${ingresos.total_ordenes || 0}</strong></p>
            <p>Ingresos de órdenes entregadas: <strong>${ingresos.ingresos || 0} Bs.</strong></p>
            <p>Importe de órdenes pendientes: <strong>${ingresos.pendiente_cobro || 0} Bs.</strong></p>
        `;

        document.getElementById("totalIngresos").textContent = `${ingresos.ingresos || 0} Bs.`;

        document.getElementById("reporteServicios").innerHTML = servicios.map(s => `
            <p>
                <strong>${s.nombre_servicio}</strong> -
                Cantidad: ${s.cantidad_solicitada} -
                Ingresos: ${s.ingresos} Bs.
            </p>
        `).join("");

    } catch (error) {
        alert(error.message);
    }
}


// EVENTOS
document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("btnLogin").addEventListener("click", iniciarSesion);

    document.getElementById("btnCargarClientes").addEventListener("click", cargarClientes);

    document.getElementById("btnCerrar").addEventListener("click", cerrarSesion);

    document.getElementById("btnGuardarCliente").addEventListener("click", guardarCliente);

    document.getElementById("btnGuardarServicio").addEventListener("click", guardarServicio);

    document.getElementById("btnAgregarDetalle").addEventListener("click", agregarDetalle);

    document.getElementById("btnGuardarOrden").addEventListener("click", guardarOrden);

    document.getElementById("detallesOrden").addEventListener("click", (evento) => {
        if (evento.target.classList.contains("quitarDetalle")) {
            const filas = document.querySelectorAll(".detalle");

            if (filas.length > 1) {
                evento.target.closest(".detalle").remove();
            }
        }
    });

});
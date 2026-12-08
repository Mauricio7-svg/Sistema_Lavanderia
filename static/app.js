let tokenJWT = "";

async function iniciarSesion() {
  const usuario = document.getElementById("usuario").value;
  const password = document.getElementById("password").value;
  const estado = document.getElementById("estadoLogin");

  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ usuario, password })
  });

  const data = await res.json();
  if (res.ok && data.token) {
    tokenJWT = data.token;
    estado.textContent = "Sesión iniciada con JWT";
  } else {
    estado.textContent = data.error || "Error al iniciar sesión";
  }
}

async function cargarClientes() {
  const cuerpo = document.getElementById("cuerpoClientes");
  const res = await fetch("/api/clientes");
  const clientes = await res.json();

  cuerpo.innerHTML = "";
  if (!Array.isArray(clientes)) return;

  clientes.forEach((c) => {
    const fila = document.createElement("tr");
    fila.innerHTML = `
      <td>${c.id}</td>
      <td>${c.nombre}</td>
      <td>${c.telefono}</td>
      <td>${c.direccion}</td>
    `;
    cuerpo.appendChild(fila);
  });
}

document.getElementById("btnLogin").addEventListener("click", iniciarSesion);
document.getElementById("btnCargarClientes").addEventListener("click", cargarClientes);
window.addEventListener("DOMContentLoaded", cargarClientes);
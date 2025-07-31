function login() {
  const name = document.getElementById('username').value.trim();

  if (name === "") {
    alert("Por favor escribe tu nombre.");
    return;
  }

  // Guardamos el nombre en localStorage
  localStorage.setItem("username", name);

  // Redirigimos al panel
  window.location.href = "dashboard.html";
}

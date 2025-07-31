// Simple user storage (for demo purposes only - not secure for production)
let users = [
    { username: "admin", password: "admin123" }
];

// DOM Elements
const loginForm = document.getElementById('login-form');
const registerForm = document.getElementById('register-form');
const showRegister = document.getElementById('show-register');
const showLogin = document.getElementById('show-login');
const loginBox = document.querySelector('.login-box');
const registerBox = document.getElementById('register-box');
const appContainer = document.getElementById('app-container');

// Event Listeners
loginForm.addEventListener('submit', handleLogin);
registerForm.addEventListener('submit', handleRegister);
showRegister.addEventListener('click', showRegisterForm);
showLogin.addEventListener('click', showLoginForm);

// Functions
function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    // Check if user exists
    const user = users.find(u => u.username === username && u.password === password);
    
    if (user) {
        // Successful login
        alert('Login successful!');
        loginBox.style.display = 'none';
        appContainer.style.display = 'block';
        // Here you would typically load the main application
    } else {
        alert('Invalid username or password');
    }
}

function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('reg-username').value;
    const password = document.getElementById('reg-password').value;
    const confirm = document.getElementById('reg-confirm').value;

    // Basic validation
    if (password !== confirm) {
        alert('Passwords do not match');
        return;
    }

    // Check if username already exists
    if (users.some(u => u.username === username)) {
        alert('Username already exists');
        return;
    }

    // Add new user
    users.push({ username, password });
    alert('Registration successful! Please login.');
    showLoginForm();
}

function showRegisterForm(e) {
    if (e) e.preventDefault();
    loginBox.style.display = 'none';
    registerBox.style.display = 'block';
}

function showLoginForm(e) {
    if (e) e.preventDefault();
    registerBox.style.display = 'none';
    loginBox.style.display = 'block';
}
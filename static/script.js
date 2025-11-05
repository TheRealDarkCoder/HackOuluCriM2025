// Tab switching functionality
const tabTriggers = document.querySelectorAll(".tab-trigger");
const tabContents = document.querySelectorAll(".tab-content");

tabTriggers.forEach((trigger) => {
  trigger.addEventListener("click", () => {
    const targetTab = trigger.getAttribute("data-tab");

    // Remove active class from all triggers and contents
    tabTriggers.forEach((t) => t.classList.remove("active"));
    tabContents.forEach((c) => c.classList.remove("active"));

    // Add active class to clicked trigger and corresponding content
    trigger.classList.add("active");
    document.getElementById(`${targetTab}-tab`).classList.add("active");
  });
});

// Login form handling
const loginForm = document.getElementById("login-form");
loginForm.addEventListener("submit", (e) => {
  e.preventDefault();

  const email = document.getElementById("login-email").value;
  const password = document.getElementById("login-password").value;

  console.log("Login attempt:", { email, password });

  alert("Coming Soon... Make sure to register for CriM2025 first!");
});

// Register form handling
const registerForm = document.getElementById("register-form");
registerForm.addEventListener("submit", (e) => {
  e.preventDefault();

  const email = document.getElementById("register-email").value;
  const password = document.getElementById("register-password").value;
  const confirmPassword = document.getElementById("register-confirm").value;

  // Check if passwords match
  if (password !== confirmPassword) {
    alert("ERROR: ACCESS_CODE mismatch. Please ensure both codes match.");
    return;
  }

  console.log("Register attempt:", { email, password });

  alert("Coming Soon... Make sure to register for CriM2025 first!");
});

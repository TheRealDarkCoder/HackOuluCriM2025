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

// Show message function
function showMessage(message, type = "error") {
  const messageDiv = document.createElement("div");
  messageDiv.className = `message-alert ${type}`;
  messageDiv.textContent = message;
  messageDiv.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 1rem 1.5rem;
    background-color: ${type === "success" ? "rgba(0, 255, 65, 0.2)" : "rgba(255, 0, 128, 0.2)"};
    border: 2px solid ${type === "success" ? "var(--primary)" : "var(--accent)"};
    border-radius: 0.5rem;
    color: var(--foreground);
    font-family: 'Roboto Mono', monospace;
    font-size: 0.875rem;
    z-index: 1000;
    animation: slideIn 0.3s ease-out;
    max-width: 400px;
    box-shadow: 0 0 20px ${type === "success" ? "rgba(0, 255, 65, 0.3)" : "rgba(255, 0, 128, 0.3)"};
  `;

  document.body.appendChild(messageDiv);

  setTimeout(() => {
    messageDiv.style.animation = "slideOut 0.3s ease-in";
    setTimeout(() => messageDiv.remove(), 300);
  }, 4000);
}

// Add animations
const style = document.createElement("style");
style.textContent = `
  @keyframes slideIn {
    from {
      transform: translateX(400px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  @keyframes slideOut {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(400px);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);

// Login form handling
const loginForm = document.getElementById("login-form");
loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const email = document.getElementById("login-email").value;
  const password = document.getElementById("login-password").value;
  const submitButton = loginForm.querySelector("button[type='submit']");

  // Disable button during submission
  submitButton.disabled = true;
  submitButton.textContent = "> AUTHENTICATING...";

  try {
    const formData = new FormData();
    formData.append("email", email);
    formData.append("password", password);

    const response = await fetch("/login", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (data.success) {
      showMessage(data.message, "success");
      setTimeout(() => {
        window.location.href = data.redirect;
      }, 1000);
    } else {
      showMessage(data.message, "error");
      submitButton.disabled = false;
      submitButton.textContent = "> AUTHENTICATE";
    }
  } catch (error) {
    showMessage(
      "ERROR: Connection to terminal failed. Please try again.",
      "error",
    );
    submitButton.disabled = false;
    submitButton.textContent = "> AUTHENTICATE";
  }
});

// Register form handling
const registerForm = document.getElementById("register-form");
registerForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const email = document.getElementById("register-email").value;
  const password = document.getElementById("register-password").value;
  const confirmPassword = document.getElementById("register-confirm").value;
  const submitButton = registerForm.querySelector("button[type='submit']");

  // Check if passwords match
  if (password !== confirmPassword) {
    showMessage(
      "ERROR: ACCESS_CODE mismatch. Please ensure both codes match.",
      "error",
    );
    return;
  }

  // Disable button during submission
  submitButton.disabled = true;
  submitButton.textContent = "> REGISTERING...";

  try {
    const formData = new FormData();
    formData.append("email", email);
    formData.append("password", password);
    formData.append("confirm_password", confirmPassword);

    const response = await fetch("/register", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (data.success) {
      showMessage(data.message, "success");
      setTimeout(() => {
        window.location.href = data.redirect;
      }, 1000);
    } else {
      showMessage(data.message, "error");
      submitButton.disabled = false;
      submitButton.textContent = "> REGISTER_NEW_USER";
    }
  } catch (error) {
    showMessage(
      "ERROR: Connection to terminal failed. Please try again.",
      "error",
    );
    submitButton.disabled = false;
    submitButton.textContent = "> REGISTER_NEW_USER";
  }
});

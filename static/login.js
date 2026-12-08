const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");
const loginButton = loginForm.querySelector('button[type="submit"]');

loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    if (loginButton.disabled) {
        return;
    }

    loginError.hidden = true;
    loginError.textContent = "";

    loginButton.disabled = true;
    loginButton.textContent = "Logging in...";

    try {
        const response = await fetch(loginForm.action, {
            method: "POST",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            },
            body: new FormData(loginForm)
        });

        if (!response.headers.get("content-type")?.includes("application/json")) {
            throw new Error("Unexpected server response");
        }

        const data = await response.json();

        if (response.ok && data.success) {
            window.location.href = data.redirect;
            return;
        }

        loginError.textContent = data.error || "Unable to log in.";
        loginError.hidden = false;

        document.getElementById("password").value = "";

    } catch (error) {
        loginError.textContent = "Unable to log in. Please refresh the page and try again.";
        loginError.hidden = false;

    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "Login";
    }
});
const emailInput = document.getElementById("register-email");
const emailStatus = document.getElementById("email-status");
const csrfToken = document.querySelector(
    'input[name="csrf_token"]'
).value;

let timer;
let requestId = 0;

emailInput.addEventListener("input", function () {
    clearTimeout(timer);

    const currentRequest = ++requestId;
    const email = emailInput.value.trim().toLowerCase();

    emailStatus.textContent = "";

    if (!email || !emailInput.validity.valid) {
        return;
    }

    timer = setTimeout(async function () {
        emailStatus.textContent = "Checking email...";
        emailStatus.style.color = "#666666";

        try {
            const response = await fetch("/check-email", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    csrf_token: csrfToken
                })
            });

            if (!response.ok) {
                throw new Error("Request failed");
            }

            const data = await response.json();

            if (currentRequest !== requestId) {
                return;
            }

            if (data.available) {
                emailStatus.textContent = "Email is available.";
                emailStatus.style.color = "#245438";
            } else {
                emailStatus.textContent = "This email is already registered.";
                emailStatus.style.color = "#c0392b";
            }

        } catch (error) {
            if (currentRequest === requestId) {
                emailStatus.textContent = "Unable to check email.";
                emailStatus.style.color = "#c0392b";
            }
        }
    }, 500);
});
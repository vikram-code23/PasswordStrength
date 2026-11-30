
const passwordInput = document.getElementById("password");
const analyzeBtn = document.getElementById("analyzeBtn");
const toggleBtn = document.getElementById("togglePassword");

const results = document.getElementById("results");
const strength = document.getElementById("strength");
const score = document.getElementById("score");
const progress = document.getElementById("progress");
const passwordType = document.getElementById("passwordType");
const feedback = document.getElementById("feedback");

// Show and hide password
toggleBtn.addEventListener("click", () => {

    const isHidden = passwordInput.type === "password";

    passwordInput.type = isHidden ? "text" : "password";

    toggleBtn.textContent = isHidden ? "Hide" : "Show";

});

// Analyze password
analyzeBtn.addEventListener("click", async () => {

    const password = passwordInput.value;

    if (!password) {
        alert("Please enter a password.");
        return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    results.hidden = true;

    try {

        const response = await fetch("/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                password: password
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed.");
        }

        // Display strength
        results.hidden = false;

        strength.textContent = data.strength + " Password";

        strength.className = data.strength.toLowerCase();

        // Display score
        score.textContent = "Score: " + data.score + "/100";

        progress.style.width = data.score + "%";

        progress.style.background =
            data.strength === "Strong" ? "#16a34a" :
            data.strength === "Medium" ? "#d97706" : "#dc2626";

        // Display password type
        passwordType.textContent = data.type;

        // Display feedback safely
        feedback.replaceChildren();

        data.feedback.forEach(message => {

            const li = document.createElement("li");

            li.textContent = message;

            feedback.appendChild(li);

        });

    } catch (error) {

        alert(error.message);

    } finally {

        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "Analyze Password";

    }

});

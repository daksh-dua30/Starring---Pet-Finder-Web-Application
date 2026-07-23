const loginTab = document.getElementById("loginTab");
const signupTab = document.getElementById("signupTab");
const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");

const loginEmailInput = document.getElementById("loginEmail");
const loginPasswordInput = document.getElementById("loginPassword");
const signupNameInput = document.getElementById("signupName");
const signupEmailInput = document.getElementById("signupEmail");
const signupPasswordInput = document.getElementById("signupPassword");

let isAwaitingOtpVerification = false;

loginTab.onclick = function () {
  loginTab.classList.add("active");
  signupTab.classList.remove("active");
  loginForm.style.display = "block";
  signupForm.style.display = "none";
  resetSignupUiState();
};

signupTab.onclick = function () {
  signupTab.classList.add("active");
  loginTab.classList.remove("active");
  signupForm.style.display = "block";
  loginForm.style.display = "none";
};

function resetSignupUiState() {
  isAwaitingOtpVerification = false;
  const otpContainer = document.getElementById("otpFieldContainer");
  if (otpContainer) otpContainer.remove();
  signupNameInput.style.display = "block";
  signupPasswordInput.style.display = "block";
  signupEmailInput.disabled = false;
  const submitBtn = signupForm.querySelector("button[type='submit']");
  if (submitBtn) submitBtn.innerHTML = "Sign Up";
}

loginForm.addEventListener("submit", async function (e) {
  e.preventDefault();
  try {
    const response = await fetch("http://127.0.0.1:5000/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: loginEmailInput.value,
        password: loginPasswordInput.value,
      }),
    });
    const data = await response.json();
    if (data.success) {
      // SECURE: Save JWT token to localStorage for authorization
      if (data.token) {
        localStorage.setItem("token", data.token);
      }
      localStorage.setItem("user", JSON.stringify(data));
      alert("Login Successful!");

      // ✅ FIX: Redirect directly to inquiry.html if pending pet exists
      let pendingPet = localStorage.getItem("pendingPet");
      if (pendingPet) {
        window.location.href = "inquiry.html?id=" + pendingPet;
      } else {
        window.location.href = "index.html";
      }
    } else {
      alert(data.message || "Incorrect email or password.");
    }
  } catch (error) {
    alert("Unable to process request. Verify Flask server status.");
  }
});

signupForm.addEventListener("submit", async function (e) {
  e.preventDefault();
  const inputEmail = signupEmailInput.value.trim().toLowerCase();

  if (!inputEmail.endsWith("@gmail.com")) {
    alert("Account creation failed! We only accept valid @gmail.com accounts.");
    return;
  }

  // PHASE 2: SUBMIT CODE FOR VERIFICATION
  if (isAwaitingOtpVerification) {
    const otpValue = document
      .getElementById("signupOtpVerificationCode")
      .value.trim();
    if (!otpValue) {
      alert("Please input the 6-digit security code sent to your email.");
      return;
    }

    try {
      const response = await fetch("http://127.0.0.1:5000/verify-otp", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: inputEmail, otp: otpValue }),
      });
      const data = await response.json();
      if (data.success) {
        alert(
          "Email verified successfully! Your account is activated. Please log in.",
        );
        resetSignupUiState();
        signupForm.reset();
        loginTab.click();
      } else {
        alert(data.message || "Verification failed. Incorrect code.");
      }
    } catch (err) {
      alert("Error running security verification check.");
    }
    return;
  }

  // PHASE 1: INITIAL SUBMISSION (TRIGGERS EMAIL DELIVERY)
  try {
    const response = await fetch("http://127.0.0.1:5000/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: signupNameInput.value,
        email: inputEmail,
        password: signupPasswordInput.value,
      }),
    });
    const data = await response.json();

    if (data.success && data.requiresVerification) {
      alert(data.message);

      isAwaitingOtpVerification = true;
      signupNameInput.style.display = "none";
      signupPasswordInput.style.display = "none";
      signupEmailInput.disabled = true;

      const otpDiv = document.createElement("div");
      otpDiv.id = "otpFieldContainer";
      otpDiv.innerHTML = `
                <label style="margin-top: 15px; display: block; font-weight: bold; color: #d65a31;">Security Verification Code</label>
                <input type="text" id="signupOtpVerificationCode" placeholder="Enter 6-Digit Code" maxlength="6" required 
                       style="width: 100%; padding: 10px; margin-top: 5px; border: 2px solid #d65a31; border-radius: 4px;">
            `;
      signupForm.insertBefore(otpDiv, signupForm.querySelector("button"));
      signupForm.querySelector("button").innerHTML = "Verify & Complete Signup";
    } else {
      alert(data.message || "Registration failed.");
    }
  } catch (error) {
    alert("Registration request failed. Ensure the backend server is running.");
  }
});

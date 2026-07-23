// success.js - Render Success Receipt Confirmation Data
const params = new URLSearchParams(window.location.search);
const request = params.get("request");
const user = JSON.parse(localStorage.getItem("user"));

if (user && document.getElementById("message")) {
    document.getElementById("message").innerHTML = `
    Thank you <strong>${user.name}</strong> for choosing adoption!
    <br><br>
    Your adoption request has been submitted successfully.
    <br><br>
    Our team will review your request and contact you using your registered email address if this pet is available.
    <br><br>
    You can continue exploring other pets while we process your request.
    `;
}

if (request && document.getElementById("requestNumber")) {
    document.getElementById("requestNumber").innerHTML = "Request ID : " + request;
}
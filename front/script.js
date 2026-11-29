const API_URL = "http://127.0.0.1:5000/predict";
const RISK_CLASSES = { "low risk": "low", "mid risk": "mid", "high risk": "high" };

const form = document.getElementById("risk-form");
const resultBox = document.getElementById("result");

function showResult(text, cssClass) {
  resultBox.textContent = text;
  resultBox.className = `result ${cssClass}`;
}

function readForm() {
  const data = {};
  for (const input of form.querySelectorAll("input")) {
    data[input.name] = Number(input.value);
  }
  return data;
}

async function classify(event) {
  event.preventDefault();
  if (!form.checkValidity()) {
    showResult("Please fill in all fields within the allowed ranges.", "error");
    return;
  }
  const button = form.querySelector("button");
  button.disabled = true;
  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readForm()),
    });
    const body = await response.json();
    if (!response.ok) {
      showResult(body.error || "Could not classify the data.", "error");
      return;
    }
    showResult(`Result: ${body.label}`, RISK_CLASSES[body.risk] || "error");
  } catch (error) {
    showResult("Could not reach the API. Make sure the back-end is running.", "error");
  } finally {
    button.disabled = false;
  }
}

form.addEventListener("submit", classify);

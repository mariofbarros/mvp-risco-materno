// Endereço da API Flask. Funciona tanto abrindo o index.html direto quanto pela própria API.
const API_URL = "http://127.0.0.1:5000/predict";
// Mapeia a classe retornada pela API para a classe CSS que define a cor do resultado.
const RISK_CLASSES = { "low risk": "low", "mid risk": "mid", "high risk": "high" };

const form = document.getElementById("risk-form");
const resultBox = document.getElementById("result");

// Exibe uma mensagem na caixa de resultado com a cor correspondente.
function showResult(text, cssClass) {
  resultBox.textContent = text;
  resultBox.className = `result ${cssClass}`;
}

// Monta o JSON da requisição. O "name" de cada input é igual ao nome do atributo no modelo.
function readForm() {
  const data = {};
  for (const input of form.querySelectorAll("input")) {
    data[input.name] = Number(input.value);
  }
  return data;
}

async function classify(event) {
  // Impede o envio padrão do formulário (que recarregaria a página).
  event.preventDefault();
  // Validação no navegador usando min/max/required do HTML. A API valida de novo no back-end.
  if (!form.checkValidity()) {
    showResult("Please fill in all fields within the allowed ranges.", "error");
    return;
  }
  const button = form.querySelector("button");
  // Desabilita o botão durante a requisição para evitar cliques duplicados.
  button.disabled = true;
  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readForm()),
    });
    const body = await response.json();
    // Erro 400 da API: mostra a mensagem de validação enviada pelo back-end.
    if (!response.ok) {
      showResult(body.error || "Could not classify the data.", "error");
      return;
    }
    showResult(`Result: ${body.label}`, RISK_CLASSES[body.risk] || "error");
  } catch (error) {
    // Falha de rede: normalmente a API não está rodando.
    showResult("Could not reach the API. Make sure the back-end is running.", "error");
  } finally {
    button.disabled = false;
  }
}

form.addEventListener("submit", classify);

// URL base da API FastAPI.
// Ajuste se o backend estiver rodando em outra porta ou host.
const API_BASE_URL = "http://127.0.0.1:8000";

const form = document.getElementById("translate-form");
const imageInput = document.getElementById("image-input");
const targetLanguageSelect = document.getElementById("target-language");
const sourceLanguageInput = document.getElementById("source-language");
const translateButton = document.getElementById("translate-button");

const statusMessage = document.getElementById("status-message");
const originalTextElement = document.getElementById("original-text");
const translatedTextElement = document.getElementById("translated-text");

/**
 * Atualiza o texto de status da interface.
 * @param {string} message Mensagem a ser exibida.
 * @param {"default"|"error"|"success"} type Tipo da mensagem.
 */
function setStatus(message, type = "default") {
  statusMessage.textContent = message || "";
  statusMessage.classList.remove("error", "success");
  if (type === "error") {
    statusMessage.classList.add("error");
  } else if (type === "success") {
    statusMessage.classList.add("success");
  }
}

/**
 * Limpa a área de texto original e traduzido.
 */
function clearOutput() {
  originalTextElement.textContent = "";
  translatedTextElement.textContent = "";
}

/**
 * Lida com o envio do formulário de tradução.
 */
form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const file = imageInput.files[0];
  if (!file) {
    setStatus("Selecione uma imagem antes de traduzir.", "error");
    return;
  }

  const targetLanguage = targetLanguageSelect.value;
  const sourceLanguage = sourceLanguageInput.value.trim();

  clearOutput();
  setStatus("Enviando imagem e executando OCR + tradução...", "default");
  translateButton.disabled = true;

  try {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("target_language", targetLanguage);
    if (sourceLanguage) {
      formData.append("source_language", sourceLanguage);
    }

    const response = await fetch(`${API_BASE_URL}/upload-image`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      // Tenta extrair mensagem detalhada da API.
      let detail = "Ocorreu um erro ao processar a imagem.";
      try {
        const errorBody = await response.json();
        if (errorBody && errorBody.detail) {
          detail = Array.isArray(errorBody.detail)
            ? errorBody.detail.map((d) => d.msg || d).join(" | ")
            : errorBody.detail;
        }
      } catch {
        // Ignora erros ao ler o corpo de erro.
      }

      setStatus(detail, "error");
      translateButton.disabled = false;
      return;
    }

    const data = await response.json();

    // Preenche os campos de saída com os textos retornados.
    originalTextElement.textContent = data.original_text || "";
    translatedTextElement.textContent = data.translated_text || "";

    setStatus("Tradução concluída com sucesso!", "success");
  } catch (error) {
    console.error("Erro na requisição:", error);
    setStatus(
      "Erro de conexão com o servidor. Verifique se o backend está em execução.",
      "error"
    );
  } finally {
    translateButton.disabled = false;
  }
});

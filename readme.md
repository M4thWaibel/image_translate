# MenuTranslate

> ⚠️ **Status: Em Desenvolvimento**

MenuTranslate é uma aplicação simples que permite enviar uma imagem de cardápio, rótulo ou placa, extrair o texto usando OCR com Tesseract e traduzir o texto para outro idioma usando a API da OpenAI. [web:16][web:20]

---

## Visão geral

- **Backend**: FastAPI (Python) com endpoints para upload de imagem, OCR e tradução. [web:11]
- **OCR**: Tesseract OCR via biblioteca `pytesseract`. [web:16][web:28]
- **Tradução**: API da OpenAI, usando um modelo da família GPT-4o. [web:20]
- **Frontend**: HTML + CSS + JavaScript puro, consumindo a API via `fetch()`.

---

## Estrutura do projeto

```text
/menu-translate
  /backend
    main.py
    requirements.txt
    /services
      ocr_service.py
      translation_service.py

  /frontend
    index.html
    styles.css
    app.js

  README.md
```

---

## Pré-requisitos

- Python 3.10+ instalado.
- Node não é necessário, pois o frontend é estático (HTML/CSS/JS).
- Tesseract OCR instalado no sistema.
- Uma chave válida da API da OpenAI.

---

## Instalação do Tesseract

### Windows

1. Baixe o instalador oficial do Tesseract (por exemplo, do repositório `tesseract-ocr` ou builds mantidos pela comunidade). [web:28]
2. Durante a instalação, marque a opção para adicionar o Tesseract ao `PATH`, se disponível.
3. Após instalar, se o executável não estiver no `PATH`, ajuste o caminho no `backend/services/ocr_service.py` ao criar `OCRService`, por exemplo:

```python
ocr_service = OCRService(
    tesseract_cmd=r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
```

### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-por
```

### macOS (Homebrew)

```bash
brew install tesseract
```

---

## Configuração da chave da OpenAI

1. Crie uma conta em https://platform.openai.com/ se ainda não tiver. [web:20]
2. Gere uma chave de API na área de configurações.
3. No diretório `backend/`, crie um arquivo `.env` com o conteúdo:

```env
OPENAI_API_KEY=coloque_sua_chave_aqui
```

---

## Instalando e rodando o backend

1. Entre na pasta `backend`:

```bash
cd menu-translate/backend
```

2. (Opcional) Crie e ative um ambiente virtual:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Certifique-se de que o Tesseract está instalado e acessível.

5. Certifique-se de que a variável `OPENAI_API_KEY` está configurada (arquivo `.env` ou variável de ambiente).

6. Inicie o servidor FastAPI com Uvicorn:

```bash
python -m uvicorn main:app --reload
```

ou (se o comando acima não funcionar):

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

7. A API estará disponível em: http://127.0.0.1:8000

Você pode testar o health check em: http://127.0.0.1:8000/health

A documentação automática do FastAPI estará disponível em: http://127.0.0.1:8000/docs [web:11]

---

## Rodando o frontend

O frontend é estático; basta servir os arquivos `index.html`, `styles.css` e `app.js` em um servidor HTTP simples ou abrir o `index.html` diretamente.

### Opção 1: Abrir diretamente no navegador

1. Abra o arquivo `menu-translate/frontend/index.html` com o navegador.
2. Certifique-se de que o backend está rodando em `http://127.0.0.1:8000`.
3. A tela permitirá:
   - Upload de uma imagem.
   - Escolha do idioma destino.
   - Opcionalmente, definição do idioma de origem.
   - Visualização do texto original (OCR) e traduzido.

> Observação: Em alguns navegadores, abrir o HTML diretamente pode bloquear requisições `fetch` para `http://127.0.0.1:8000` por causa de CORS origin `file://`. Caso aconteça, use a opção 2.

### Opção 2: Servir com um servidor estático simples

Na pasta `frontend/`, rode por exemplo:

```bash
python -m http.server 5500
```

Depois abra no navegador: http://127.0.0.1:5500/index.html

O backend já está configurado para aceitar CORS desses endereços.

---

## Fluxo de funcionamento

1. O usuário acessa o `index.html` no navegador.
2. Faz o upload de uma imagem (cardápio, rótulo, placa) e escolhe o idioma de destino.
3. O frontend envia a requisição `POST /upload-image` com `multipart/form-data`, contendo o arquivo da imagem e os parâmetros de idioma. [web:11]
4. O backend:
   - Valida se o arquivo é uma imagem.
   - Lê os bytes da imagem.
   - Executa OCR usando o `OCRService` (Tesseract via `pytesseract`) para extrair o texto. [web:16]
   - Usa o `TranslationService` (OpenAI) para traduzir o texto para o idioma destino. [web:20]
   - Retorna o texto original e o texto traduzido.
5. O frontend exibe o texto original e o traduzido lado a lado.

---

## Endpoints principais

| Endpoint        | Método | Descrição                                                    |
|----------------|--------|--------------------------------------------------------------|
| `/health`       | GET    | Verifica se a API está online.                              |
| `/upload-image` | POST   | Recebe imagem, executa OCR e traduz para o idioma escolhido.|

---

## Tecnologias utilizadas

- **FastAPI**: framework web moderno e performático para Python. [web:11]
- **Uvicorn**: servidor ASGI de alto desempenho para rodar o FastAPI. [web:11]
- **Pillow (PIL)**: manipulação de imagens em Python. [web:16]
- **pytesseract**: wrapper em Python para o Tesseract OCR. [web:16][web:28]
- **OpenAI Python SDK**: cliente oficial da API da OpenAI. [web:20]
- **HTML + CSS + JavaScript**: interface web leve e responsiva.

---

## Observações sobre licenças e uso

- O Tesseract OCR é mantido como software livre; verifique a licença e termos no repositório oficial antes de uso comercial. [web:28]
- A API da OpenAI é um serviço pago com termos de uso próprios; use sua chave com responsabilidade e monitore custos. [web:20]
- O código deste projeto é original, e o uso de bibliotecas externas respeita os termos de cada uma.

---

## Como gerar um .zip do projeto

Após criar a estrutura `menu-translate/` com todos os arquivos listados:

### Linux / macOS

```bash
cd ..
zip -r menu-translate.zip menu-translate
```

### Windows (PowerShell)

```powershell
cd ..
Compress-Archive -Path .\menu-translate\* -DestinationPath .\menu-translate.zip
```

Isso criará um arquivo `menu-translate.zip` pronto para ser compartilhado ou armazenado em um repositório.
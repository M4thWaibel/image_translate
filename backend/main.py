"""
Aplicação FastAPI para o projeto MenuTranslate.

Funcionalidades principais:
- Upload de imagem.
- Execução de OCR para extrair texto da imagem.
- Tradução do texto extraído para um idioma escolhido.
- Retorno do texto original e traduzido ao frontend.
"""

import os
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from services.ocr_service import OCRService
from services.translation_service import TranslationService


# Cria instância da aplicação FastAPI.
app = FastAPI(
    title="MenuTranslate API",
    description="API para OCR de imagens de cardápio e tradução para outro idioma.",
    version="1.0.0",
)

# Configura CORS para permitir chamadas do frontend (por padrão, hospedo em http://localhost:5500).
origins = [
    "http://localhost",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializa serviços de OCR e tradução.
# Em Windows, se necessário, ajustar o caminho do binário do Tesseract:
# ocr_service = OCRService(tesseract_cmd=r"C:\Program Files\Tesseract-OCR\tesseract.exe")
ocr_service = OCRService()

# A TranslationService espera a OPENAI_API_KEY nas variáveis de ambiente.
# Exemplo: export OPENAI_API_KEY="sua-chave"
translation_service: Optional[TranslationService] = None


@app.on_event("startup")
def startup_event():
    """
    Evento executado na inicialização da aplicação.
    """
    global translation_service
    try:
        translation_service = TranslationService()
    except Exception as exc:
        print(f"Erro ao inicializar TranslationService: {exc}")
        translation_service = None

@app.get("/health", tags=["system"])
async def health_check():
    """
    Endpoint simples de health check, para verificar se a API está online.
    """
    return {"status": "ok", "service": "MenuTranslate"}


@app.post("/upload-image", tags=["ocr-translate"])
async def upload_image(
    file: UploadFile = File(..., description="Imagem de cardápio, rótulo ou placa."),
    target_language: str = Form(..., description="Idioma destino (ex.: en, es, fr, pt-BR)."),
    source_language: Optional[str] = Form(
        None,
        description="Idioma de origem (opcional, se vazio será detectado automaticamente).",
    ),
):
    """
    Endpoint principal que recebe uma imagem, executa OCR e traduz o texto resultante.

    - Recebe um arquivo de imagem e parâmetros de idioma.
    - Executa OCR para extrair o texto.
    - Traduz o texto para o idioma destino usando a OpenAI.
    - Retorna o texto original e o texto traduzido.
    """
    # Validação básica de tipo de arquivo.
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem.")

    # Lê o conteúdo da imagem em memória.
    image_bytes = await file.read()

    # Executa OCR para extrair o texto.
    try:
        original_text = ocr_service.extract_text_from_bytes(image_bytes)
    except Exception as exc:
        print(f"Erro no OCR: {exc}")
        raise HTTPException(status_code=500, detail="Falha ao executar OCR na imagem.")

    if not original_text.strip():
        raise HTTPException(
            status_code=422, detail="Nenhum texto legível foi encontrado na imagem."
        )

    # Garante que o serviço de tradução está disponível.
    global translation_service
    if translation_service is None:
        raise HTTPException(
            status_code=500,
            detail="Serviço de tradução não está configurado corretamente (verifique OPENAI_API_KEY).",
        )

    # Executa tradução do texto extraído.
    try:
        translated_text = translation_service.translate(
            text=original_text,
            target_language=target_language,
            source_language=source_language,
            style="literal",
        )
    except Exception as exc:
        print(f"Erro na tradução: {exc}")
        raise HTTPException(status_code=500, detail="Falha ao traduzir o texto extraído.")

    # Retorna resposta organizada para o frontend.
    return JSONResponse(
        {
            "filename": file.filename,
            "content_type": file.content_type,
            "original_text": original_text,
            "translated_text": translated_text,
            "target_language": target_language,
            "source_language": source_language,
        }
    )

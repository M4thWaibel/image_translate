"""
Serviço responsável por realizar OCR usando Tesseract via pytesseract.
"""

from io import BytesIO
from typing import Optional

from PIL import Image
import pytesseract


class OCRService:
    """
    Classe de serviço para encapsular a lógica de OCR.
    """

    def __init__(self, tesseract_cmd: Optional[str] = None, lang: str = "eng"):
        """
        Inicializa o serviço de OCR.

        :param tesseract_cmd: Caminho completo para o executável do Tesseract
                              (necessário em Windows se não estiver no PATH).
        :param lang: Idioma padrão usado pelo Tesseract (por exemplo, "eng", "por").
        """
        if tesseract_cmd:
            # Em alguns ambientes (especialmente Windows), é necessário
            # definir explicitamente o caminho do binário do Tesseract.
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        self.lang = lang

    def extract_text_from_bytes(self, image_bytes: bytes, lang: Optional[str] = None) -> str:
        """
        Recebe os bytes de uma imagem, executa OCR e retorna o texto extraído.

        :param image_bytes: Conteúdo da imagem em bytes.
        :param lang: Idioma a ser usado pelo OCR; se None, usa o idioma padrão.
        :return: Texto extraído da imagem.
        """
        # Abre a imagem a partir dos bytes usando Pillow.
        image = Image.open(BytesIO(image_bytes))

        # Define o idioma a ser utilizado.
        ocr_lang = lang or self.lang

        # Executa OCR usando pytesseract.
        text = pytesseract.image_to_string(image, lang=ocr_lang)

        # Normaliza quebras de linha finais excessivas.
        return text.strip()

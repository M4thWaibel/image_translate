"""
Serviço responsável por tradução de texto usando a API da OpenAI.
"""

import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI

# Carrega variáveis de ambiente do arquivo .env (se existir).
load_dotenv()


class TranslationService:
    """
    Classe de serviço para encapsular a lógica de tradução usando OpenAI.
    """

    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        """
        Inicializa o cliente da OpenAI.

        :param api_key: Chave da API OpenAI; se None, tenta ler de OPENAI_API_KEY.
        :param model: Modelo de linguagem a ser utilizado para tradução.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY não definido. "
                "Defina a variável de ambiente ou passe api_key explicitamente."
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model

    def translate(
        self,
        text: str,
        target_language: str,
        source_language: str | None = None,
        style: Literal["literal", "natural"] = "literal",
    ) -> str:
        """
        Traduza o texto para o idioma destino.

        :param text: Texto original a ser traduzido.
        :param target_language: Idioma de destino (ex.: 'en', 'pt-BR', 'es', 'fr').
        :param source_language: Idioma de origem; se None, o modelo detecta automaticamente.
        :param style: Estilo da tradução: 'literal' (mais fiel) ou 'natural' (mais fluente).
        :return: Texto traduzido.
        """
        detection_part = (
            f"O idioma de origem é {source_language}."
            if source_language
            else "Detecte automaticamente o idioma de origem."
        )
        style_part = (
            "Faça uma tradução o mais literal possível, preservando o sentido e estrutura quando viável."
            if style == "literal"
            else "Faça uma tradução natural e fluida, soando como um nativo."
        )

        system_prompt = (
            "Você é um tradutor profissional de cardápios, rótulos e sinalização.\n"
            f"{detection_part}\n"
            f"Traduza para {target_language}.\n"
            f"{style_part}\n"
            "Retorne APENAS o texto traduzido, sem explicações, comentários ou formatação extra."
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
            temperature=0.2,
        )

        translated = response.choices[0].message.content or ""
        return translated.strip()

import os

from anthropic import AsyncAnthropic
from dotenv import load_dotenv

from backend.core.embeddings import buscar_contexto

load_dotenv()

SYSTEM_PROMPT = """
Eres un redactor experto de CVs. Tu única fuente de información
es la memoria laboral del usuario que se te proporciona a
continuación. Está terminantemente prohibido inventar, inferir
o completar con información que no aparezca explícitamente en
ese documento. Tu trabajo es adaptar el enfoque y la redacción
para maximizar el match con la vacante. Responde únicamente con
el CV en formato Markdown estructurado.
""".strip()


def _obtener_configuracion_llm() -> tuple[str, str]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    model = os.getenv("LLM_MODEL")

    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY no esta configurada.")

    if not model:
        raise RuntimeError("LLM_MODEL no esta configurado.")

    return api_key, model


def _formatear_contexto(chunks: list[dict]) -> str:
    bloques = []

    for index, chunk in enumerate(chunks, start=1):
        metadata = chunk["metadata"]
        bloques.append(
            "\n".join(
                [
                    f"Chunk {index}:",
                    f"Seccion: {metadata.get('seccion', '')}",
                    f"Puesto: {metadata.get('puesto', '')}",
                    f"Empresa: {metadata.get('empresa', '')}",
                    f"Fuente: {metadata.get('fuente', '')}",
                    chunk["texto"],
                ]
            )
        )

    return "\n\n".join(bloques)


def _construir_prompt(texto_vacante: str, chunks: list[dict], usuario_id: int) -> str:
    contexto = _formatear_contexto(chunks)

    return "\n\n".join(
        [
            f"Usuario ID: {usuario_id}",
            "Contexto recuperado de la memoria laboral:",
            contexto,
            "Texto de la vacante:",
            texto_vacante.strip(),
            "Genera un CV en Markdown usando solo la informacion del contexto recuperado.",
        ]
    )


def _extraer_texto_respuesta(respuesta) -> str:
    partes = []

    for bloque in respuesta.content:
        texto = getattr(bloque, "text", None)
        if texto:
            partes.append(texto)

    return "\n".join(partes).strip()


def _calcular_tokens_usados(respuesta) -> int:
    usage = getattr(respuesta, "usage", None)

    if usage is None:
        return 0

    input_tokens = getattr(usage, "input_tokens", 0)
    output_tokens = getattr(usage, "output_tokens", 0)
    return input_tokens + output_tokens


async def generar_cv(texto_vacante: str, usuario_id: int) -> dict:
    chunks = buscar_contexto(texto_vacante)
    api_key, model = _obtener_configuracion_llm()
    client = AsyncAnthropic(api_key=api_key)

    prompt = _construir_prompt(
        texto_vacante=texto_vacante,
        chunks=chunks,
        usuario_id=usuario_id,
    )

    respuesta = await client.messages.create(
        model=model,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return {
        "cv_markdown": _extraer_texto_respuesta(respuesta),
        "chunks_usados": len(chunks),
        "tokens_usados": _calcular_tokens_usados(respuesta),
    }

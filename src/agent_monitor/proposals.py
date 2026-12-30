from __future__ import annotations

import json
import os
import urllib.request

from .db import Opportunity

FEW_SHOT_EXAMPLES = """
Exemplo de tom:
"Olá! Vi a oportunidade e acredito que minha experiência com Python,
automação e integração de APIs pode contribuir com o projeto.
Posso compartilhar exemplos de código e explicar minha abordagem."
""".strip()


def build_prompt(opportunity: Opportunity, profile_summary: str) -> str:
    return f"""
Você escreve rascunhos curtos de proposta em português.
Não invente experiência, resultados, prazos ou preços.
Use no máximo 120 palavras e peça revisão humana antes do envio.

{FEW_SHOT_EXAMPLES}

Perfil:
{profile_summary}

Oportunidade:
Título: {opportunity.title}
Descrição: {opportunity.description}
""".strip()


def local_proposal(opportunity: Opportunity, profile_summary: str) -> str:
    return (
        f"Olá! Vi a oportunidade \"{opportunity.title}\" e acredito que meu perfil "
        f"pode contribuir: {profile_summary} "
        "Posso compartilhar projetos, explicar minha abordagem e alinhar escopo, "
        "prazo e disponibilidade antes de qualquer compromisso."
    )


def generate_proposal(opportunity: Opportunity, profile_summary: str) -> str:
    """Generate with Groq when configured; otherwise use a local draft."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return local_proposal(opportunity, profile_summary)

    payload = {
        "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        "messages": [
            {"role": "system", "content": "Você escreve rascunhos revisáveis."},
            {"role": "user", "content": build_prompt(opportunity, profile_summary)},
        ],
        "temperature": 0.3,
    }
    request = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()

# Agent Monitor Demo

Versão pública e sanitizada de um agente de monitoramento automatizado.

O projeto demonstra o fluxo de um agente que:

1. monitora páginas-alvo com Playwright;
2. extrai oportunidades encontradas;
3. deduplica registros com SQLite;
4. gera uma proposta personalizada com uma API de LLM;
5. expõe os resultados por uma API FastAPI.

> Este repositório não contém dados, credenciais, URLs privadas ou código de cliente. A integração com LLM é opcional: sem chave de API, o projeto usa um gerador local de proposta para demonstração e testes.

## Arquitetura

```text
Playwright -> extração -> SQLite (deduplicação) -> gerador de proposta -> FastAPI
                                      |
                                      +-> logs estruturados
```

## Stack

- Python 3.12
- Playwright
- FastAPI
- SQLite
- Docker
- Groq API opcional para geração com LLM

## Como rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
uvicorn agent_monitor.api:app --app-dir src --reload
```

Acesse `http://localhost:8000/docs`.

## Como rodar com Docker

```bash
docker build -t agent-monitor-demo .
docker run --rm -p 8000:8000 agent-monitor-demo
```

## Testes

Os testes de deduplicação e geração de proposta usam apenas a biblioteca padrão:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Variáveis de ambiente

Copie `.env.example` para `.env` e preencha apenas localmente. Nunca versione chaves reais.

```bash
GROQ_API_KEY=
GROQ_MODEL=llama-3.3-70b-versatile
DATABASE_PATH=data/agent_monitor.db
```

## Segurança e limites

- Não automatize sites contra os termos de uso deles.
- Respeite `robots.txt`, limites de requisição e autenticação.
- Não publique dados pessoais, propostas reais ou credenciais.
- Trate a saída do LLM como rascunho e revise antes de enviar qualquer mensagem.
- Este projeto é uma demonstração de arquitetura, não um robô de candidaturas em massa.

## O que aprendi construindo agentes

- Saída de LLM precisa de validação antes de virar ação.
- Deduplicação é essencial em monitoramento contínuo.
- Logs e testes importam tanto quanto o prompt.
- Automação boa precisa de limites, revisão humana e tratamento de falhas.

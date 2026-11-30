# Pokédex competitiva — documento de desenho

| | |
|---|---|
| **Status** | Aprovado |
| **Atualizado em** | 2026-11-25 |
| **Prazo** | 5 semanas |
| **Documentos relacionados** | [Checklist de entrega](checklist-entrega.md) · [Plano da fase 0](plano-fase-0.md) |

## Sumário

1. [Contexto](#1-contexto)
2. [Objetivos](#2-objetivos)
3. [Fora do escopo](#3-fora-do-escopo)
4. [Arquitetura](#4-arquitetura)
5. [Decisões](#5-decisões)
6. [Qualidade e segurança](#6-qualidade-e-segurança)
7. [Riscos](#7-riscos)
8. [Cronograma](#8-cronograma)
9. [Convenções](#9-convenções)

---

## 1. Contexto

**O que é:** um ajudante para montar times competitivos de Pokémon. A pessoa monta um time de 6, vê as fraquezas e a cobertura de tipos do time e recebe sugestões de uma IA. Os dados vêm da [PokéAPI](https://pokeapi.co/) (gratuita, sem chave).

**Para que serve o projeto:**

1. **Aprender** backend profissional em Python, fase por fase. O autor escreve o código; o Claude explica e revisa.
2. **Demonstrar** em um repositório público as práticas de um time de backend: microsserviços, testes, CI, containers, IA, revisão de código e documentação.

---

## 2. Objetivos

| # | Objetivo | Como saber que foi cumprido |
|---|---|---|
| O1 | 3 serviços Python (FastAPI) que conversam por HTTP | Os 3 sobem com `docker compose up` e respondem |
| O2 | Regras de negócio testadas | `pytest` passa em todos os serviços, sem internet |
| O3 | Automação | CI no GitHub Actions roda testes e `ruff` a cada push |
| O4 | IA que não derruba o app | Com a IA fora do ar, o app responde com a resposta de reserva |
| O5 | Autor explica cada arquivo | Cada arquivo tem o porquê registrado em `docs/aprendizado/` |
| O6 | Checklist de entrega cumprido | Todos os itens `Essencial`, `Importante` e `Condicional` em `Feito` |

### Anti-objetivos (seriam um fracasso mesmo funcionando)

- Três serviços que dividem tabelas em segredo (um monolito disfarçado).
- IA como enfeite: se ela cair ou ficar lenta, o app quebra.
- Código que o autor não consegue explicar.
- Segredos no repositório ou no frontend.
- Afirmar que o projeto roda no GCP quando não roda.

---

## 3. Fora do escopo

| Fora | Motivo |
|---|---|
| Qualquer gasto ou cartão de crédito | Restrição do projeto: custo zero |
| Deploy real no GCP | Exige conta de cobrança com cartão. No lugar: containers prontos para o Cloud Run e um guia de deploy marcado como **não executado** |
| Login e contas de usuário | Não acrescenta aprendizado proporcional ao esforço |
| Simulador de batalha ou calculadora de dano | Fora do tema (análise de time) |
| Kubernetes e filas de mensagem | HTTP simples basta para 3 serviços |
| Hospedar imagens de Pokémon | O frontend usa as URLs de sprites da PokéAPI |

**Regra da simplicidade:** se uma regra, teste, ferramenta ou arquivo não se paga claramente, fica de fora. Checagens de segurança e de correção sempre ficam, porque são baratas.

---

## 4. Arquitetura

```
                 ┌─────────────────┐
                 │  Página React   │
                 └────────┬────────┘
                          │ HTTP
                 ┌────────▼────────┐        ┌──────────────────┐
                 │  servico_times  │ ─────► │ servico_coletor  │ ───► PokéAPI
                 └───┬─────────┬───┘        └────────┬─────────┘
                     │         │                     │
          ┌──────────▼───┐     │            ┌────────▼─────────┐
          │  servico_ia  │     │            │ Postgres         │
          └──────┬───────┘     │            │ schema "coletor" │
                 │             │            └──────────────────┘
                 ▼    ┌────────▼─────────┐
             Gemini   │ Postgres         │
                      │ schema "times"   │
                      └──────────────────┘
```

| Serviço | Responsabilidade | Dados |
|---|---|---|
| **servico_coletor** | Busca Pokémon (tipos, atributos base, habilidades) na PokéAPI e guarda em cache. Expõe `GET /pokemon/{nome}`. | schema `coletor` |
| **servico_times** | Único serviço que o frontend chama. Salva times, calcula fraquezas e cobertura (Python puro em `dominio/`), busca os 6 Pokémon em paralelo e pede sugestões ao servico_ia. | schema `times` |
| **servico_ia** | Recebe a análise de um time, chama o Gemini e devolve sugestões. Tem tempo limite e resposta de reserva sem IA. | nenhum |

**Regras da arquitetura:**

- Um único Postgres, **um schema por serviço**, sem consultas entre schemas.
- Serviços sem estado; toda configuração vem de variáveis de ambiente (inclusive `PORT`, que o Cloud Run espera).
- Falha de outro serviço é tratada como falha externa: tempo limite, no máximo 2 novas tentativas e resposta 503 clara.

---

## 5. Decisões

Formato ADR (*Architecture Decision Record*): cada linha registra o que foi decidido, o que mais se considerou e por quê. Qualquer decisão pode ser revista; a revisão vira uma nova linha.

| # | Decisão | Alternativas consideradas | Motivo |
|---|---|---|---|
| D1 | **Python** | Go, Node.js | O autor já usa Python; Go exigiria aprender a linguagem do zero no prazo |
| D2 | **FastAPI** | Flask | O autor já conhece; valida entradas com tipos (Pydantic) |
| D3 | **Tema conhecido (Pokémon)** | Tema de negócio novo | O esforço vai para backend e nuvem, não para entender o assunto |
| D4 | **Um Postgres, um schema por serviço** | Um banco por serviço | Mais barato e simples, ainda com isolamento real |
| D5 | **Gemini (plano gratuito do Google AI Studio)** | Outras APIs de IA | Gratuito e sem cartão (conferido em 2026-11-18). Limites: cota de requisições e uso dos dados pelo Google, por isso só dados públicos de Pokémon são enviados |
| D6 | **Local primeiro (docker-compose)** | Nuvem desde o início | Custo zero e ciclo de teste rápido |
| D7 | **Deploy público só se gratuito e sem cartão** | Deploy pago | Candidato: Render + Neon. Reconferir na fase 7, porque planos gratuitos mudam. Plano B: demo gravada no README |
| D8 | **GCP mostrado, não executado** | Deploy no GCP | Exige cartão. Entrega: containers prontos e guia de deploy marcado como não executado |
| D9 | **`venv` + `pip`** | `uv`, `poetry` | Uma ferramenta a menos para aprender agora |
| D10 | **`pytest` + `ruff`, configurados no `pyproject.toml`** | `flake8` + `black` + `isort` | Uma ferramenta só para estilo, erros e segurança |
| D11 | **Alembic, um conjunto de migrations na raiz** | Um Alembic por serviço | Menos configuração. `psycopg` puro ou SQLAlchemy: decidido na fase 1 |
| D12 | **Comunicação por HTTP** | Fila de mensagens | Suficiente para 3 serviços; menos infraestrutura |

---

## 6. Qualidade e segurança

| Área | Regra |
|---|---|
| Banco | Só consultas parametrizadas (sem SQL injection) |
| Entrada | Validada com Pydantic; limite de tamanho do corpo das requisições |
| Chamadas externas | Tempo limite em todas; no máximo 2 novas tentativas |
| Segredos | Só em variáveis de ambiente; `.env` no `.gitignore` |
| Navegador | CORS restritivo |
| PokéAPI | Respostas em cache, para respeitar o uso justo |
| Código | `ruff` (estilo, erros e segurança), Clean Code, o mais simples possível |
| Dependências | `pip-audit` na conferência final |

---

## 7. Riscos

| Risco | Impacto | O que fazer |
|---|---|---|
| Cronograma atrasa | Fases finais incompletas | Cortar na ordem da seção 8 |
| Plano gratuito do Gemini muda ou acaba | servico_ia sem IA | Resposta de reserva já é requisito; trocar de provedor se preciso |
| Hospedagem gratuita insuficiente para 3 serviços | Sem deploy público | Plano B: demo gravada |
| PokéAPI fora do ar | Coletor sem dados novos | Cache continua servindo; 503 claro para o resto |

---

## 8. Cronograma

| Semana | Fase | Entrega | Conceitos de Python | Itens do checklist |
|---|---|---|---|---|
| 1 | 0 | Ambiente + módulo de efetividade de tipos | venv, módulos, `Enum`, exceções, dicionários, `pytest` | 1, 2, 9, 11 |
| 1–2 | 1 | servico_coletor | `httpx`, JSON, FastAPI, Pydantic, tempos limite, Postgres | 2–9 |
| 2–3 | 2 | servico_times (CRUD + análise) | rotas, `TestClient`, injeção de dependência | 4–7, 9, 10 |
| 3 | 3 | servico_ia | APIs externas, segredos, resposta de reserva | 7, 8, 9 |
| 4 | 4 | Busca em paralelo no servico_times | `async`/`await`, `asyncio.gather`, cancelamento | 1 |
| 4 | 5 | Página React + TypeScript (Vite), mínima | fetch, estado, uma tabela | 1 |
| 5 | 6 | Dockerfiles, docker-compose, GitHub Actions | containers, CI | 11–14 |
| 5 | 7 | README final, arquitetura, guia de deploy no GCP (não executado) | conceitos de nuvem | 15–18 |

Cada fase termina com um pull request revisado antes do merge.

**Ordem de corte se atrasar:**

1. Itens `Opcional` do checklist (mypy e demonstração)
2. Alembic vira um único arquivo SQL
3. Deploy público
4. Acabamento do React
5. Extras da resposta de reserva da IA

**Nunca cortar:** testes, documentação e as fases 0 a 4.

---

## 9. Convenções

| Assunto | Regra |
|---|---|
| Idioma do código | Português, sem acentos nos identificadores e nomes de arquivo |
| Estilo de nomes | `snake_case` para funções, variáveis e arquivos; `PascalCase` para classes; MAIÚSCULAS para constantes e membros de Enum |
| Fica em inglês | Palavras reservadas, biblioteca padrão, prefixo `test_` do pytest, comandos e valores vindos da PokéAPI (`"fire"`) |
| Commits | Pequenos, um assunto cada, em português, no imperativo, sem prefixo. Ex.: `Adiciona busca de Pokémon por nome` |
| Branches | Uma por fase (`fase-N-assunto`), integrada à `main` por pull request |
| Documentação | README em inglês; documentos em `docs/` em português |

**Fica para decidir durante a construção:** nomes de endpoints e formato dos dados, esquemas das tabelas, texto do prompt da IA, pastas internas de cada serviço, componentes React, hospedagem gratuita final e como criar o Postgres do teste de integração.

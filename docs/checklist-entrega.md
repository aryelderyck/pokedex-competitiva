# Checklist de entrega

O projeto está pronto quando todos os itens `Essencial`, `Importante` e `Condicional` estiverem em `Feito`. Ver também o [documento de desenho](desenho.md).

**Como usar**

- No fim de cada fase, o status é atualizado conferindo o critério "Como verificar" de cada item.
- Um item só vira `Feito` quando o critério passa de verdade.
- Status possíveis: `A fazer` · `Em andamento` · `Feito`.

**Prioridades**

| Prioridade | Significado |
|---|---|
| Essencial | Entra sempre |
| Importante | Entra, mas cai se faltar tempo |
| Condicional | Entra porque a condição se cumpre |
| Opcional | Só se sobrar tempo |

---

## Resumo

| # | Item | Fase | Prioridade | Status |
|---|---|---|---|---|
| **Base** | | | | |
| 1 | [Repositório e commits legíveis](#1-repositório-e-commits-legíveis) | todas | Essencial | A fazer |
| 2 | [`.env.example` e `.gitignore`](#2-envexample-e-gitignore) | 0 e 1 | Essencial | A fazer |
| 3 | [Configuração centralizada](#3-configuração-centralizada) | 1 | Importante | A fazer |
| 4 | [Migrations (Alembic)](#4-migrations-alembic) | 1 | Condicional | A fazer |
| 5 | [Validação dos dados de entrada](#5-validação-dos-dados-de-entrada) | 1–2 | Essencial | A fazer |
| 6 | [Documentação da API](#6-documentação-da-api) | 1–2 | Essencial | A fazer |
| **Robustez e testes** | | | | |
| 7 | [Falha de serviço externo tratada](#7-falha-de-serviço-externo-tratada) | 1–3 | Essencial | A fazer |
| 8 | [Validação da resposta externa](#8-validação-da-resposta-externa) | 1 e 3 | Importante | A fazer |
| 9 | [Testes unitários](#9-testes-unitários) | 0–3 | Essencial | A fazer |
| 10 | [Teste de integração](#10-teste-de-integração) | 2 | Essencial | A fazer |
| **Automação** | | | | |
| 11 | [Linter e formatador (ruff)](#11-linter-e-formatador-ruff) | 0 | Importante | A fazer |
| 12 | [Checagem de tipos (mypy)](#12-checagem-de-tipos-mypy) | 6 | Opcional | A fazer |
| 13 | [Docker Compose](#13-docker-compose) | 6 | Essencial | A fazer |
| 14 | [CI no GitHub Actions](#14-ci-no-github-actions) | 6 | Essencial | A fazer |
| **Entrega** | | | | |
| 15 | [README em inglês](#15-readme-em-inglês) | 0 a 7 | Essencial | A fazer |
| 16 | [Limitações conhecidas](#16-limitações-conhecidas) | 7 | Essencial | A fazer |
| 17 | [Demonstração](#17-demonstração) | 7 | Opcional | A fazer |
| 18 | [Conferência final de segurança e código](#18-conferência-final-de-segurança-e-código) | 7 | Essencial | A fazer |

---

## Base

### 1. Repositório e commits legíveis

- **O que fazer:** repositório público. Commits pequenos, um assunto por commit, mensagem curta em português, no imperativo, sem prefixo. Ex.: `Adiciona busca de Pokémon por nome`.
- **Como verificar:** `git log --oneline` conta a história do projeto sem abrir o código.

### 2. `.env.example` e `.gitignore`

- **O que fazer:** `.env.example` na raiz com todas as variáveis de todos os serviços, só com valores falsos. O `.env` verdadeiro fica no `.gitignore`.
- **Como verificar:** clonar, copiar `.env.example` para `.env` e rodar funciona sem pedir nada. Nenhum segredo no histórico do Git.

### 3. Configuração centralizada

- **O que fazer:** em cada serviço, um único módulo lê as variáveis de ambiente (endereço da PokéAPI, tempo limite, tempo de cache etc.).
- **Como verificar:** nenhum valor de configuração espalhado pelo código. Trocar um valor não exige editar vários arquivos.

### 4. Migrations (Alembic)

- **Condição:** entra porque o projeto tem banco.
- **O que fazer:** um conjunto de migrations na raiz cria os schemas `coletor` e `times`. Cada mudança de tabela vira uma migration versionada.
- **Como verificar:** `alembic upgrade head` cria o banco do zero numa máquina limpa.

### 5. Validação dos dados de entrada

- **O que fazer:** parâmetros de rota e de consulta validados com Pydantic (tipos, limites, valores permitidos) em todos os serviços.
- **Como verificar:** entrada inválida retorna 422 ou 404 com mensagem útil, nunca 500.

### 6. Documentação da API

- **O que fazer:** documentação automática do FastAPI (`/docs`) em cada serviço, com descrição e exemplo nos endpoints principais.
- **Como verificar:** `/docs` abre e cada endpoint tem descrição e exemplo.

## Robustez e testes

### 7. Falha de serviço externo tratada

- **O que fazer:** tempo limite definido, no máximo 2 novas tentativas, falha vira resposta 503 clara, e o que já está em cache continua sendo servido.
- **Onde vale:** coletor → PokéAPI · times → coletor · times → ia (com resposta de reserva).
- **Como verificar:** um teste simula o serviço fora do ar e o app responde de forma controlada, sem cair.

### 8. Validação da resposta externa

- **O que fazer:** se a PokéAPI devolver campo ausente ou formato inesperado, ou o Gemini devolver JSON inválido, o app trata e registra o problema em vez de quebrar.
- **Como verificar:** teste com resposta incompleta ou inválida passa e não gera 500.

### 9. Testes unitários

- **O que fazer:** `pytest` nas regras de negócio, com serviços externos simulados (*mock*).
- **Como verificar:** rodam em segundos e sem internet.

### 10. Teste de integração

- **O que fazer:** pelo menos 1 fluxo completo: requisição → servico_times → servico_coletor → cache ou banco → resposta, com a PokéAPI simulada.
- **Como verificar:** o teste passa e falha se uma das camadas for quebrada.

## Automação

### 11. Linter e formatador (ruff)

- **O que fazer:** `ruff` para estilo e erros comuns, configurado no `pyproject.toml`, com as regras de segurança ligadas.
- **Como verificar:** `ruff check .` e `ruff format --check .` passam sem avisos.

### 12. Checagem de tipos (mypy)

- **O que fazer:** anotações de tipo nas funções e `mypy` rodando.
- **Como verificar:** `mypy` passa sem erros.

### 13. Docker Compose

- **O que fazer:** `Dockerfile` de cada serviço e `docker-compose.yml` que sobe tudo (3 serviços, Postgres e a página).
- **Como verificar:** numa máquina limpa com Docker, `docker compose up` deixa tudo no ar.

### 14. CI no GitHub Actions

- **O que fazer:** workflow que roda testes e `ruff` a cada push e pull request, com selo de status no README.
- **Como verificar:** um push com teste quebrado deixa a verificação vermelha.

## Entrega

### 15. README em inglês

- **O que fazer:** nesta ordem: o que é e qual problema resolve; tecnologias; como rodar (com e sem Docker); variáveis de ambiente; como rodar os testes; exemplo de uso; limitações conhecidas.
- **Como verificar:** alguém de fora executa o projeto em até 10 minutos usando só o README.

### 16. Limitações conhecidas

- **O que fazer:** seção do README com o que o app ainda não faz bem, escrita no fim com as limitações reais (ex.: cache some ao reiniciar, sem autenticação).
- **Como verificar:** pelo menos 3 limitações reais, honestas e específicas.

### 17. Demonstração

- **O que fazer:** prints ou GIF curto no README. Deploy gratuito só se for simples.
- **Como verificar:** pelo menos 1 imagem do app funcionando no README.

### 18. Conferência final de segurança e código

- **O que fazer:** passada final conferindo:
  - [ ] nenhum segredo no histórico do Git
  - [ ] consultas ao banco parametrizadas (sem SQL injection)
  - [ ] entrada validada em todos os endpoints
  - [ ] dependências sem vulnerabilidades conhecidas (`pip-audit`)
  - [ ] sem erros de lógica conhecidos
  - [ ] código simplificado e em Clean Code
- **Como verificar:** a lista acima toda marcada e os problemas corrigidos antes de publicar.

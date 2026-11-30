# Plano da fase 0 — Ambiente e módulo de efetividade de tipos

| | |
|---|---|
| **Objetivo** | Um módulo Python testado que responde: "quanto dano um ataque do tipo X causa num Pokémon de tipo(s) Y?" |
| **Semana** | 1 |
| **Branch** | `fase-0-tipos` |
| **Itens do checklist** | 1 (commits), 2 (`.gitignore`), 9 (testes unitários), 11 (`ruff`) |
| **Tecnologias** | Python 3.11+, só a biblioteca padrão no código; `pytest` e `ruff` para desenvolver |
| **Esforço estimado** | cerca de 3 dias |
| **Documentos relacionados** | [Desenho](desenho.md) · [Checklist](checklist-entrega.md) |

## Sumário

- [Como este plano funciona](#como-este-plano-funciona)
- [Resultado final](#resultado-final)
- [Tarefa 1 — Ambiente e repositório](#tarefa-1--ambiente-e-repositório)
- [Tarefa 2 — O tipo `Tipo` e sua validação](#tarefa-2--o-tipo-tipo-e-sua-validação)
- [Tarefa 3 — Tabela de tipos e `multiplicador`](#tarefa-3--tabela-de-tipos-e-multiplicador)
- [Tarefa 4 — `perfil_de_defesa`](#tarefa-4--perfil_de_defesa)
- [Tarefa 5 — Conferência, anotações e pull request](#tarefa-5--conferência-anotações-e-pull-request)
- [Apêndice A — Tabela de tipos](#apêndice-a--tabela-de-tipos)

---

## Como este plano funciona

**Modo tutor:** o autor escreve todo o código e a configuração; o Claude explica e revisa.

Todas as tarefas seguem o mesmo molde:

| Bloco | Conteúdo |
|---|---|
| **Objetivo** | O que a tarefa entrega, numa frase |
| **Arquivos** | O que é criado ou alterado, e por quê |
| **Conceito** | O que o Claude explica antes de começar |
| **Passos** | Uma ação por passo, com o resultado esperado |
| **Pronto quando** | O critério para fechar a tarefa |

Os passos seguem o ciclo de TDD (*test-driven development*, desenvolvimento guiado por testes):

```
escrever o teste ──► rodar: FALHA ──► escrever o código ──► rodar: PASSA ──► commit
```

---

## Resultado final

### Estrutura de arquivos

```
pokedex-competitiva/
├── .gitignore
├── README.md
├── pyproject.toml
├── requirements-dev.txt
├── docs/
│   ├── desenho.md
│   ├── plano-fase-0.md
│   ├── checklist-entrega.md
│   └── aprendizado/
│       └── fase-0.md
└── servico_times/
    ├── dominio/
    │   ├── tipos.py
    │   ├── tabela.py
    │   └── efetividade.py
    └── testes/
        ├── test_tipos.py
        ├── test_tabela.py
        └── test_efetividade.py
```

### Interfaces (usadas pelas próximas fases)

```python
# servico_times/dominio/tipos.py
class Tipo(Enum): ...                           # 18 membros; o valor é o texto da PokéAPI ("fire")
class ErroTipoDesconhecido(Exception): ...
def todos_os_tipos() -> tuple[Tipo, ...]        # os 18 tipos, em ordem fixa
def interpretar_tipo(texto: str) -> Tipo        # tira espaços, põe em minúsculo e valida

# servico_times/dominio/efetividade.py
class ErroDefesaInvalida(Exception): ...
def multiplicador(ataque: Tipo, defesa: Sequence[Tipo]) -> float
def perfil_de_defesa(defesa: Sequence[Tipo]) -> dict[Tipo, float]   # as 18 chaves
```

### Membros do `Tipo`, em ordem

| # | Membro | Valor | # | Membro | Valor |
|---|---|---|---|---|---|
| 1 | `NORMAL` | `normal` | 10 | `VOADOR` | `flying` |
| 2 | `FOGO` | `fire` | 11 | `PSIQUICO` | `psychic` |
| 3 | `AGUA` | `water` | 12 | `INSETO` | `bug` |
| 4 | `ELETRICO` | `electric` | 13 | `PEDRA` | `rock` |
| 5 | `PLANTA` | `grass` | 14 | `FANTASMA` | `ghost` |
| 6 | `GELO` | `ice` | 15 | `DRAGAO` | `dragon` |
| 7 | `LUTADOR` | `fighting` | 16 | `SOMBRIO` | `dark` |
| 8 | `VENENO` | `poison` | 17 | `ACO` | `steel` |
| 9 | `TERRA` | `ground` | 18 | `FADA` | `fairy` |

### Regras do domínio

- Funções que falham **levantam exceções** (`raise`); quem chama trata com `try/except`.
- Os multiplicadores possíveis são exatamente `0`, `0.25`, `0.5`, `1`, `2` e `4`. Todos são exatos em ponto flutuante, então os testes podem comparar com `==`.

### Entradas perigosas (cada uma tem teste)

| # | Entrada | Comportamento esperado | Tarefa |
|---|---|---|---|
| 1 | `"Fire "`, `"FIRE"` | Aceita | 2 |
| 2 | `""`, `"fire; DROP TABLE types"`, `None`, `123` | `ErroTipoDesconhecido`, nunca outra exceção | 2 |
| 3 | Defesa `None`, vazia, com 3 tipos ou com tipo repetido | `ErroDefesaInvalida` | 3 |
| 4 | Texto puro (`"fire"`) no lugar de um `Tipo` | `ErroTipoDesconhecido` | 3 |
| 5 | Alterar o dicionário devolvido | Não altera a tabela nem o próximo resultado | 4 |

---

## Tarefa 1 — Ambiente e repositório

**Objetivo:** ambiente isolado, ferramentas instaladas e configuradas, documentos no repositório.

**Arquivos**

| Arquivo | Por que existe | Por que ali | Alternativa descartada |
|---|---|---|---|
| `.venv/` (fora do Git) | Isola as bibliotecas deste projeto | Raiz: o VS Code o encontra sozinho | Python global (mistura projetos); `uv`/`poetry` (mais uma ferramenta) |
| `.gitignore` | Impede que lixo e segredos entrem no Git | Raiz: vale para todo o repositório | `.git/info/exclude` (não vai junto com o repositório) |
| `requirements-dev.txt` | Lista as ferramentas para instalar com um comando | Raiz: onde `pip` e CI procuram | Declarar no `pyproject.toml` (exige descrever o projeto como pacote) |
| `pyproject.toml` | Configura `pytest` e `ruff` num só lugar | Raiz: as ferramentas o procuram subindo as pastas | `pytest.ini` + `ruff.toml` (mais arquivos) |
| `README.md` | Capa do repositório, em inglês | Raiz: o GitHub o mostra na página inicial | — |
| `docs/*.md` | Desenho, plano e checklist | `docs/`: separa documentação de código | Wiki do GitHub (fica fora dos PRs) |

**Conceito:** ambiente virtual, `pip`, configuração em TOML, branches e "um PR por fase".

**Passos**

- [x] **1.** Instalar o Python 3.11+. → `python --version` mostra 3.11 ou mais.
- [x] **2.** Entrar na pasta do repositório clonado.
- [x] **3.** Criar e ativar o ambiente: `python -m venv .venv` e `.venv\Scripts\activate`. → o terminal mostra `(.venv)`.
- [x] **4.** Criar o `.gitignore` com `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/` e `.env`. → `git check-ignore -v .env` aponta a regra.
- [x] **5.** Criar o `requirements-dev.txt` (`pytest`, `ruff`) e rodar `pip install -r requirements-dev.txt`. → `python -m pytest --version` e `ruff --version` mostram versões.
- [x] **6.** Criar o `pyproject.toml` com `pythonpath`, as regras `E`, `F`, `I`, `S` e a exceção `S101` nos testes. → `ruff check .` passa e `python -m pytest` mostra `no tests ran`.
- [x] **7.** Escrever o `README.md` (nome, uma frase, `Status: work in progress`) e colocar os documentos em `docs/`. `docs/` fica no `.gitignore` (decisão do autor: documentos só locais). → `git status --short` mostra `README.md`, `.gitignore`, `pyproject.toml` e `requirements-dev.txt`, e não mostra `.venv` nem `docs/`.
- [x] **8.** Commit na `main` (`Configura ambiente e ferramentas de desenvolvimento`), push, criar a branch `fase-0-tipos`. → `git branch` mostra `* fase-0-tipos`.

**Pronto quando:** o commit está no GitHub e você está na branch `fase-0-tipos`.

---

## Tarefa 2 — O tipo `Tipo` e sua validação

**Objetivo:** representar os 18 tipos e converter texto da PokéAPI em `Tipo` com segurança.

**Arquivos**

| Arquivo | Por que existe | Por que ali |
|---|---|---|
| `servico_times/dominio/tipos.py` | Define o `Tipo` e a conversão de texto | `dominio/`: regra pura, sem web nem banco. `servico_times/`: só este serviço usa |
| `servico_times/testes/test_tipos.py` | Testa o `tipos.py` | `testes/`: convenção do Python, separa teste de produção |

**Conceito:** `Enum` (por que é melhor que texto solto), exceções próprias (`class ...(Exception)`, `raise`, `pytest.raises`), por que devolver tupla e não lista (imutabilidade), testes parametrizados (`@pytest.mark.parametrize`).

**Produz:** `Tipo`, `ErroTipoDesconhecido`, `todos_os_tipos`, `interpretar_tipo`.

**Passos**

- [ ] **1. Escrever os testes** em `test_tipos.py`:

  | Teste | Casos |
  |---|---|
  | `test_interpretar_tipo_valido` (parametrizado) | `"fire"` → `FOGO` · `"Fire"` → `FOGO` · `"  WATER\n"` → `AGUA` · `"fairy"` → `FADA` |
  | `test_interpretar_tipo_invalido` (parametrizado) | `""` · `"fíre"` · `"fire water"` · `"fire; DROP TABLE types"` · `None` · `123` → todos levantam `ErroTipoDesconhecido` |
  | `test_todos_os_tipos` | é `tuple` · tem 18 itens · sem repetidos · primeiro é `NORMAL` · último é `FADA` |

- [ ] **2. Rodar** `python -m pytest servico_times/testes/test_tipos.py -v`. → **FALHA** (`ModuleNotFoundError`: o módulo ainda não existe).
- [ ] **3. Implementar** `tipos.py`:
  - `Tipo`: `Enum` com os 18 membros na ordem da tabela de membros.
  - `todos_os_tipos()`: devolve `tuple(Tipo)`.
  - `interpretar_tipo(texto)`:
    1. se `texto` não for `str` → `ErroTipoDesconhecido`;
    2. `texto.strip().lower()`;
    3. converte com `Tipo(valor)`; se der `ValueError` → `ErroTipoDesconhecido`, com mensagem que **não** repete a entrada.
- [ ] **4. Rodar** o mesmo comando. → **PASSA**.
- [ ] **5. Commit:** `Adiciona Tipo, interpretar_tipo e todos_os_tipos`.

**Pronto quando:** os testes passam, `ruff check .` passa e o commit está feito.

---

## Tarefa 3 — Tabela de tipos e `multiplicador`

**Objetivo:** guardar a tabela de tipos e calcular o multiplicador de um ataque contra uma defesa de 1 ou 2 tipos.

**Arquivos**

| Arquivo | Por que existe | Por que separado |
|---|---|---|
| `servico_times/dominio/tabela.py` | A tabela de tipos (só dados) | Dados mudam por motivo diferente da lógica; juntar deixaria o arquivo longo |
| `servico_times/dominio/efetividade.py` | O cálculo (`multiplicador`) | Só regras, fácil de revisar |
| `servico_times/testes/test_tabela.py` | Pega erros de digitação na tabela | — |
| `servico_times/testes/test_efetividade.py` | Testa o cálculo | — |

**Conceito:** dicionários (inclusive aninhados, e `.get(chave, 1)` para "ausente vale 1"), `isinstance`, `set` para achar repetidos, ordem certa de validação.

**Consome:** `Tipo`, `todos_os_tipos`, `ErroTipoDesconhecido`.
**Produz:** `TABELA_DE_TIPOS`, `ErroDefesaInvalida`, `multiplicador`.

**Passos**

- [ ] **1. Escrever o teste da tabela** em `test_tabela.py` — `test_tabela_de_tipos`:
  - toda chave externa e interna é um `Tipo`;
  - todo valor é `0`, `0.5` ou `2`;
  - exatamente **51** entradas valem `2`, **61** valem `0.5` e **8** valem `0` (contadas no Apêndice A).
- [ ] **2. Escrever os testes do multiplicador** em `test_efetividade.py` (parametrizados):

  | Teste | Ataque → defesa = resultado |
  |---|---|
  | `test_multiplicador_tipo_unico` | `AGUA → [FOGO] = 2` · `FOGO → [AGUA] = 0.5` · `NORMAL → [FANTASMA] = 0` · `ELETRICO → [TERRA] = 0` · `NORMAL → [NORMAL] = 1` · `FADA → [DRAGAO] = 2` · `DRAGAO → [FADA] = 0` · `TERRA → [VOADOR] = 0` |
  | `test_multiplicador_tipo_duplo` | `GELO → [DRAGAO, VOADOR] = 4` · `PEDRA → [FOGO, VOADOR] = 4` · `FOGO → [AGUA, PEDRA] = 0.25` · `TERRA → [FOGO, VOADOR] = 0` · `LUTADOR → [NORMAL, FANTASMA] = 0` · `ELETRICO → [AGUA, TERRA] = 0` · `PLANTA → [AGUA, TERRA] = 4` |
  | `test_multiplicador_defesa_invalida` | defesa `None` · `[]` · três tipos · `[FOGO, FOGO]` → `ErroDefesaInvalida` |
  | `test_multiplicador_tipo_desconhecido` | ataque `"fire"` → `ErroTipoDesconhecido` · defesa `["fire"]` → `ErroTipoDesconhecido` |

- [ ] **3. Rodar** `python -m pytest servico_times/testes -v`. → **FALHA** (módulos não existem).
- [ ] **4. Implementar** `TABELA_DE_TIPOS: dict[Tipo, dict[Tipo, float]]` em `tabela.py`, digitada a partir do Apêndice A. Só as entradas diferentes de `1`. Um membro digitado errado quebra no `import`, o que ajuda a achar o erro.
- [ ] **5. Implementar** `ErroDefesaInvalida` e `multiplicador(ataque, defesa)` em `efetividade.py`, validando **nesta ordem**:

  | # | Checagem | Se falhar |
  |---|---|---|
  | 1 | `ataque` é um `Tipo` | `ErroTipoDesconhecido` |
  | 2 | `defesa` não é `None` nem vazia, e tem no máximo 2 itens | `ErroDefesaInvalida` |
  | 3 | todo item da `defesa` é um `Tipo` | `ErroTipoDesconhecido` |
  | 4 | não há tipos repetidos | `ErroDefesaInvalida` |

  Depois, começando de `1.0`, multiplicar `TABELA_DE_TIPOS[ataque].get(d, 1)` para cada tipo `d` da defesa.
- [ ] **6. Rodar** `python -m pytest servico_times/testes -v`. → **PASSA**. Se `test_tabela_de_tipos` falhar, corrija os **dados**, não o teste.
- [ ] **7. Commit:** `Adiciona tabela de tipos e multiplicador`.

**Pronto quando:** todos os testes passam, `ruff check .` passa e o commit está feito.

---

## Tarefa 4 — `perfil_de_defesa`

**Objetivo:** para uma defesa, devolver o multiplicador de cada um dos 18 tipos de ataque.

**Arquivos**

| Arquivo | Mudança |
|---|---|
| `servico_times/dominio/efetividade.py` | Acrescenta `perfil_de_defesa` |
| `servico_times/testes/test_efetividade.py` | Acrescenta os testes abaixo |

**Conceito:** por que devolver um dicionário novo protege a tabela; compreensão de dicionário (`{k: v for ...}`).

**Consome:** `multiplicador`, `todos_os_tipos`.
**Produz:** `perfil_de_defesa`.

**Passos**

- [ ] **1. Escrever os testes:**

  | Teste | Verifica |
  |---|---|
  | `test_perfil_de_defesa_agua_terra` | 18 chaves · `PLANTA = 4` · `ELETRICO = 0` · `FOGO = 0.5` · `NORMAL = 1` |
  | `test_perfil_de_defesa_devolve_dicionario_novo` | após `perfil[Tipo.FOGO] = 99`, uma nova chamada devolve `FOGO = 0.5` |
  | `test_perfil_de_defesa_defesa_invalida` | `None` e três tipos → `ErroDefesaInvalida` |

- [ ] **2. Rodar** `python -m pytest servico_times/testes -k perfil_de_defesa`. → **FALHA** (`perfil_de_defesa` não existe).
- [ ] **3. Implementar** `perfil_de_defesa(defesa)`, chamando `multiplicador` uma vez para cada tipo de `todos_os_tipos()`.
- [ ] **4. Rodar** `python -m pytest servico_times/testes`. → **PASSA**.
- [ ] **5. Commit:** `Adiciona perfil_de_defesa`.

**Pronto quando:** todos os testes passam, `ruff check .` passa e o commit está feito.

---

## Tarefa 5 — Conferência, anotações e pull request

**Objetivo:** conferir a qualidade, registrar o aprendizado e integrar a fase à `main`.

**Arquivos**

| Arquivo | Mudança |
|---|---|
| `docs/aprendizado/fase-0.md` | Novo: suas anotações, em português |
| `docs/checklist-entrega.md` | Atualiza o status dos itens 1, 2, 9 e 11 |
| `README.md` | Acrescenta como instalar e rodar os testes |

**Passos**

- [ ] **1. Conferir:**

  | Comando | Esperado |
  |---|---|
  | `ruff format --check .` | nenhum arquivo a reformatar (se houver, rodar `ruff format .`) |
  | `ruff check .` | `All checks passed!` |
  | `python -m pytest` | tudo passa |

- [ ] **2. Revisar o próprio código** com o Claude:
  - Alguma entrada causa uma exceção que não seja das nossas?
  - Alguma função pode ficar mais curta sem perder clareza?
- [ ] **3. Escrever** `docs/aprendizado/fase-0.md`: para cada arquivo, por que existe, por que está naquela pasta e quais eram as alternativas; e uma lista curta de "o que aprendi sobre Python".
- [ ] **4. Atualizar o checklist:**

  | Item | Novo status | Motivo |
  |---|---|---|
  | 1 — commits | Em andamento | Vale para todas as fases |
  | 2 — `.env.example` e `.gitignore` | Em andamento | `.gitignore` pronto; `.env.example` vem na fase 1 |
  | 9 — testes unitários | Em andamento | Continua nas fases 1 a 3 |
  | 11 — `ruff` | Feito | Só se `ruff check .` e `ruff format --check .` passarem |

- [ ] **5. Atualizar o `README.md`:** comandos para criar o ambiente e rodar `python -m pytest`, e uma linha sobre a tabela de tipos.
- [ ] **6. Pull request:** push da `fase-0-tipos`, abrir PR para a `main`, revisão do Claude, correções e merge. → depois do merge, a `main` tem tudo e `python -m pytest` passa.

**Pronto quando:** o PR foi aprovado e integrado à `main`.

---

## Apêndice A — Tabela de tipos

Geração 6 em diante, 18 tipos. Só as entradas diferentes de 1×. Os nomes estão como a PokéAPI escreve; no código, use os membros do `Tipo`.

| Ataque | 2× contra | 0,5× contra | 0× contra |
|---|---|---|---|
| normal | — | rock, steel | ghost |
| fire | grass, ice, bug, steel | fire, water, rock, dragon | — |
| water | fire, ground, rock | water, grass, dragon | — |
| electric | water, flying | electric, grass, dragon | ground |
| grass | water, ground, rock | fire, grass, poison, flying, bug, dragon, steel | — |
| ice | grass, ground, flying, dragon | fire, water, ice, steel | — |
| fighting | normal, ice, rock, dark, steel | poison, flying, psychic, bug, fairy | ghost |
| poison | grass, fairy | poison, ground, rock, ghost | steel |
| ground | fire, electric, poison, rock, steel | grass, bug | flying |
| flying | grass, fighting, bug | electric, rock, steel | — |
| psychic | fighting, poison | psychic, steel | dark |
| bug | grass, psychic, dark | fire, fighting, poison, flying, ghost, steel, fairy | — |
| rock | fire, ice, flying, bug | fighting, ground, steel | — |
| ghost | psychic, ghost | dark | normal |
| dragon | dragon | steel | fairy |
| dark | psychic, ghost | fighting, dark, fairy | — |
| steel | ice, rock, fairy | fire, water, electric, steel | — |
| fairy | fighting, dragon, dark | fire, poison, steel | — |

**Totais (usados no teste da tabela):** 51 entradas de 2× · 61 de 0,5× · 8 de 0×.

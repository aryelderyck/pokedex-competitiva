# pokedex-competitiva

A helper for building competitive Pokémon teams: it shows type weaknesses and coverage, and suggests improvements.

Status: work in progress

## Development setup

Requires Python 3.11 or newer.

    python -m venv .venv
    .venv\Scripts\activate   # activate it on Windows
    pip install -r requirements-dev.txt

## Running the tests

    python -m pytest
    ruff check .   # the command that checks the code style

## Type effectiveness

`servico_times/dominio/` holds the Pokémon type chart and the functions built on it. For example, `multiplicador(Tipo.GELO, [Tipo.DRAGAO, Tipo.VOADOR])` returns `4`, because Ice is super effective against both Dragon and Flying.
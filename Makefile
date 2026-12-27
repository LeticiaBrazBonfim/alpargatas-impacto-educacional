ifeq ($(MAKECMDGOALS),)
$(error Informe um comando como 'make run'. Consulte o README.md)
endif

PYTHON := uv run --no-project --python 3.12 \
	--with-requirements requirements.txt --with-requirements aplicacao/requirements.txt \
	python -B
ATUALIZAR := $(PYTHON) dbt_transformations/scripts/atualizar_base_consulta.py
SERVIR := $(PYTHON) -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
RAIZ_PUBLICA := data/work/demo-local
CONTROLE_PUBLICO := $(RAIZ_PUBLICA)/publico/base/atual.json
CONTROLE_REAL := data/work/demo-real-atual.json
PACOTE ?= aplicacao/pacote
EMPACOTAR = $(PYTHON) aplicacao/pacote_publico.py
PARAMETROS_PACOTE := --controle "$(CONTROLE_PUBLICO)" --pacote "$(PACOTE)"

.PHONY: run run-real build build-real build-parquets test test-real test-dbt check-files package check-package ci
.NOTPARALLEL:

run test: export ALPARGATAS_MODO := sintetica
run test: export ALPARGATAS_DUCKDB := $(CONTROLE_PUBLICO)
run-real test-real: export ALPARGATAS_MODO := real
run-real test-real: export ALPARGATAS_DUCKDB :=

run: $(CONTROLE_PUBLICO)
	$(SERVIR)

run-real: $(CONTROLE_REAL)
	$(SERVIR)

build $(CONTROLE_PUBLICO):
	$(ATUALIZAR) --raiz $(RAIZ_PUBLICA) --ambiente publico --fontes-do-repositorio

build-real $(CONTROLE_REAL):
	$(ATUALIZAR) --raiz data --ambiente privado

build-parquets:
	$(PYTHON) src/gerar_parquets_publicos.py

test: $(CONTROLE_PUBLICO)
	$(PYTHON) aplicacao/validar.py

test-real: $(CONTROLE_REAL)
	$(PYTHON) aplicacao/validar.py

test-dbt:
	$(PYTHON) dbt_transformations/tests/fixtures/validar.py

check-files:
	$(PYTHON) .github/scripts/verificar_arquivos.py

package: $(CONTROLE_PUBLICO)
	$(EMPACOTAR) gerar $(PARAMETROS_PACOTE)

check-package:
	$(EMPACOTAR) validar $(PARAMETROS_PACOTE)

ifeq ($(GITHUB_ACTIONS),true)
.PHONY: install-ci-deps
ci: PYTHON := python -B
ci: check-files install-ci-deps test-dbt

install-ci-deps:
	$(PYTHON) -m pip --disable-pip-version-check install \
		-c requirements.txt -c aplicacao/requirements.txt \
		dbt-core dbt-duckdb duckdb pandas pyarrow openpyxl fastapi
else
ci: check-files test-dbt
endif

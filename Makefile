# Makefile de automação – Projeto Full Pipeline
# Requisitos externos: pyenv (opcional), docker, docker compose, npm

PYTHON ?= python3
VENV ?= .venv
BACKEND_DIR=src/backend
FRONTEND_DIR=src/frontend
PROJECT_DIR=$(PWD)
REQ_BASE=$(BACKEND_DIR)/requirements.txt
REQ_ML=$(BACKEND_DIR)/requirements-ml.txt

.PHONY: help
help:
	@echo 'Alvos disponíveis:'
	@echo '  make env           -> cria venv (Python 3.11 recomendado)'
	@echo '  make deps          -> instala dependências base backend'
	@echo '  make deps-ml       -> instala dependências de NLP/ML'
	@echo '  make backend       -> roda backend local (uvicorn)'
	@echo '  make consumer      -> roda consumer local (fila)'
	@echo '  make frontend      -> roda frontend (Vite)'
	@echo '  make test          -> executa pytest end-to-end (WHISPER_TEST_MODE=1)'
	@echo '  make up            -> docker compose up (mongodb, rabbitmq, prometheus, grafana, backend, consumer)'
	@echo '  make down          -> docker compose down'
	@echo '  make logs          -> docker compose logs -f backend consumer'
	@echo '  make clean-venv    -> remove venv'
	@echo '  make clean-db      -> remove dados locais (mongo volume ./data)'
	@echo '  make kill-port     -> mata processo que estiver usando porta APP_PORT (default 8000)'
	@echo '  make reset         -> derruba stack, remove container avulso rabbitmq, limpa dados e sobre novamente'

$(VENV)/bin/activate: $(REQ_BASE)
	@echo 'Criando venv em $(VENV)...'
	$(PYTHON) -m venv $(VENV)
	. $(VENV)/bin/activate && pip install --upgrade pip
	env | grep PYTHON || true
	touch $(VENV)/bin/activate

env: $(VENV)/bin/activate

deps: env
	@echo 'Instalando dependências base...'
	. $(VENV)/bin/activate && pip install -r $(REQ_BASE)

deps-ml: env
	@echo 'Instalando dependências ML...'
	[ -f $(REQ_ML) ] && . $(VENV)/bin/activate && pip install -r $(REQ_ML) || echo 'Arquivo requirements-ml.txt não encontrado'

backend: deps
	@echo 'Iniciando backend (localhost:8000)...'
	. $(VENV)/bin/activate && cd $(BACKEND_DIR) && uvicorn app.main:app --reload

consumer: deps
	@echo 'Iniciando consumer (fila)...'
	. $(VENV)/bin/activate && cd src/project && python receiver/consumer.py

frontend:
	@echo 'Instalando deps frontend e iniciando Vite...'
	cd $(FRONTEND_DIR) && npm install && npm run dev

WHISPER_TEST_MODE?=1

test: deps
	@echo 'Rodando testes end-to-end (stub whisper)...'
	. $(VENV)/bin/activate && cd $(BACKEND_DIR) && WHISPER_TEST_MODE=$(WHISPER_TEST_MODE) pytest -k e2e -vv

up:
	docker compose up -d --build

logs:
	docker compose logs -f backend consumer

down:
	docker compose down

clean-venv:
	rm -rf $(VENV)

clean-db:
	rm -rf data/*
	@echo 'Dados em ./data removidos (mongo volume local).'

APP_PORT ?= 8000

kill-port:
	@echo 'Verificando processos na porta $(APP_PORT)...'
	-PORT_PIDS=$$(lsof -ti tcp:$(APP_PORT)); \
	if [ -n "$$PORT_PIDS" ]; then \
	  echo 'Matando PIDs:' $$PORT_PIDS; \
	  kill -9 $$PORT_PIDS || true; \
	else \
	  echo 'Nenhum processo encontrado na porta $(APP_PORT)'; \
	fi

reset: down
	@echo 'Removendo container avulso rabbitmq (se existir)...'
	- docker rm -f rabbitmq 2>/dev/null || true
	@echo 'Limpando dados locais de Mongo...'
	rm -rf data/*
	@echo 'Subindo stack novamente...'
	$(MAKE) up

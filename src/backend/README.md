# Backend

Abaixo está a estrutura de pastas e instruções de como executar a aplicação.

---

## 📂 Estrutura de Pastas

```
backend/
│── app/
│   │── main.py              # Ponto de entrada da aplicação
│   │── config.py            # Configurações gerais
│   │── dependencies.py      # Dependências reutilizáveis
│   │
│   ├── api/                 # Rotas organizadas por módulos
│   │   │── routers.py       # Inclui e organiza todos os endpoints
│   │      
│   │
│   ├── services/            # Regras de negócio
│   └── utils/               # Funções auxiliares
│
│── tests/                   # Testes unitários
│── README.md
```

---

## ▶️ Como Executar o Projeto

1. Puxe as dependências para a máquina:

```bash
npm i
```

2. Acesse a pasta raiz (`backend/`) e execute o servidor:

```bash
uvicorn app.main:app --reload
```

- `app.main:app` → significa **(pasta.arquivo:variável)**  
  - `app` = nome da pasta onde está o `main.py`  
  - `main` = nome do arquivo (`main.py`)  
  - `app` = variável FastAPI (`app = FastAPI()`)  

3. Acesse no navegador:
- [http://127.0.0.1:8000](http://127.0.0.1:8000) → rota raiz  
- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) → documentação Swagger  

### Endpoints Principais (atualizados)

- `POST /uploadaudio/` → Enfileira áudio para transcrição assíncrona (RabbitMQ)
- `POST /stt/transcribe` → Transcrição síncrona (Whisper direto)
- `POST /nlp/evaluate` → Avalia uma transcrição (arquivo legacy ou Mongo)
- `GET /transcricoes` → Lista transcrições/atendimentos (Mongo + paginação)
- `GET /transcricoes/{id}` → Detalhe de uma transcrição

### Fluxo Assíncrono (Upload → Fila → Consumer → NLP → Mongo)

1. Frontend chama `POST /uploadaudio/` com o arquivo.
2. Mensagem vai para fila `transcription.audio` contendo áudio em Base64 e metadados.
3. `consumer.py` consome, transcreve via Whisper, salva JSON (legacy) e insere documento no Mongo (`status=transcribed`).
4. (Opcional) Consumer dispara automaticamente `POST /nlp/evaluate` (padrão `CONSUMER_AUTO_EVAL=1`).
5. Endpoint de avaliação calcula nota (modelo em `nlp_model/evaluator.py`) e atualiza documento (`status=evaluated`).
6. Frontend lista usando `GET /transcricoes` e abre detalhes com `GET /transcricoes/{id}`.

Para desativar a avaliação automática no consumer defina `CONSUMER_AUTO_EVAL=0` no ambiente do serviço consumer.

### 👩‍🔬 Ambiente de NLP / ML (Instalação Opcional)

Para acelerar instalação inicial, as dependências mais pesadas (spaCy, scikit-learn, transformers etc.) foram movidas para `requirements-ml.txt`.

Passos recomendados (Python 3.11):
```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt          # base (FastAPI, Whisper, Mongo etc.)
pip install -r requirements-ml.txt       # NLP/ML extra
python -m spacy download pt_core_news_sm # se for usar modelos spaCy
```

Se estiver em Python 3.13 e der erro de build (wheels ausentes), faça downgrade para 3.11 conforme instruções na conversa.

---

## ▶️ Executando Outros Arquivos

Se você quiser executar outro arquivo que também contenha um **FastAPI**, use o mesmo padrão:

```bash
uvicorn caminho_do_arquivo:nome_da_variavel

# Exemplo
uvicorn app.previsoes:app --reload # variável app do arquivo previsões, dentro da pasta app

```

Caso os comandos acima não funcionem, tente os comandos abaixo

```bash
python -m uvicorn caminho_do_arquivo:nome_da_variavel

python -m uvicorn app.previsoes:app --reload # variável app do arquivo previsões, dentro da pasta app

```

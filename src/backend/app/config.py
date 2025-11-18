import os

ALLOWED_AUDIO_TYPES = ["audio/mpeg", "audio/wav", "audio/x-wav"]

# Diretório onde salvaremos as transcrições .json
TRANSCRICOES_DIR = os.getenv("TRANSCRICOES_DIR", "./data/transcricoes")

# URL do webhook da API de avaliação (pode ser a própria app em localhost)
EVAL_WEBHOOK_URL = os.getenv("EVAL_WEBHOOK_URL", "http://localhost:8000/nlp/evaluate")

# Caminho do modelo treinado (se/quando você salvar via notebook)
MODEL_PATH = os.getenv("MODEL_PATH", "./src/nlp-model/model.pkl")

# (Opcional) MongoDB - deixaremos comentado no uso
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "comgas")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "avaliacoes")

# Configurações para conexão com o banco de dados relacional PostgreSQL
PG_HOST = os.getenv("PG_HOST", "dpg-d3imk73uibrs73d1qer0-a.oregon-postgres.render.com")
PG_PORT = os.getenv("PG_PORT", "5432")
PG_USER = os.getenv("PG_USER", "carbonuser")
PG_PASSWORD = os.getenv("PG_PASSWORD", "oJgofbyV763HysaOlWSdH18LMChbZwpR")
PG_DB = os.getenv("PG_DB", "carbon_6e39")
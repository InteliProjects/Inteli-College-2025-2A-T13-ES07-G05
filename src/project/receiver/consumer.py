import os, sys, json, base64, tempfile, statistics, http.client, time
from pathlib import Path
from dotenv import load_dotenv
from pika.exceptions import AMQPConnectionError
from datetime import datetime, timezone
import requests
from requests.exceptions import RequestException

# Garante import do pacote 'common'
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from common.rabbitmq import get_connection, get_channel  # noqa: E402

# Ajusta sys.path para acessar backend.app.repository
BACKEND_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

try:
    from app.repository.transcricoes import inserir_transcricao  # type: ignore
except Exception:
    inserir_transcricao = None  # fallback silencioso

load_dotenv()

# ---- Configs de fila
QUEUE = os.getenv("RABBITMQ_QUEUE", "transcription.audio")

# ---- Configs de avaliação (webhook HTTP -> backend /nlp/evaluate)
API_BASE_URL   = os.getenv("API_BASE_URL", "http://localhost:8000")    # ex.: http://backend:8000 no Docker
EVAL_ENDPOINT  = os.getenv("EVAL_ENDPOINT", "/nlp/evaluate")
EVAL_URL       = API_BASE_URL.rstrip("/") + EVAL_ENDPOINT
HTTP_TIMEOUT   = float(os.getenv("HTTP_TIMEOUT", "60"))

# ---- Onde salvar as transcrições (precisa ser o MESMO path que o backend lê em TRANSCRICOES_DIR)
# Ex.: se o backend usa TRANSCRICOES_DIR="backend/data/transcricoes",
# monte o mesmo volume e mantenha esse caminho aqui também.
TRANSCRICOES_DIR = Path(os.getenv("TRANSCRICOES_DIR", str(
    Path(__file__).resolve().parents[2] / "backend" / "data" / "transcricoes"
)))
TRANSCRICOES_DIR.mkdir(parents=True, exist_ok=True)

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "turbo")  # alias opcional

def _decode_to_tempfile(payload: dict) -> str:
    b64 = payload.get("audioContent")
    if not b64:
        raise ValueError("Mensagem sem 'audioContent'")
    raw = base64.b64decode(b64)
    ct = (payload.get("contentType") or "").lower()
    suffix = ".wav" if "wav" in ct else ".mp3" if ("mp3" in ct or "mpeg" in ct) else ".bin"
    f = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    f.write(raw)
    f.flush(); f.close()
    return f.name

def _transcribe_whisper(audio_path: str) -> dict:
    """Transcreve áudio usando Whisper real ou stub de teste.

    Quando WHISPER_TEST_MODE=1 retorna texto sintético rápido,
    evitando dependências pesadas durante desenvolvimento/CI.
    """
    if WHISPER_TEST_MODE:
        fake_text = "Stub de transcrição (modo teste) para arquivo " + os.path.basename(audio_path)
        print("[consumer] WHISPER_TEST_MODE=1 - usando stub de transcrição.")
        return {"text": fake_text, "segments": [], "language": "pt"}

    try:
        import whisper  # type: ignore
    except Exception as e:
        print(f"[consumer] ERRO importando whisper: {e}. Ative WHISPER_TEST_MODE=1 se quiser evitar esta dependência.")
        raise
    print(f"[consumer] Carregando modelo Whisper='{WHISPER_MODEL}'...")
    model = whisper.load_model(WHISPER_MODEL)
    result = model.transcribe(audio_path, language="pt")
    return {
        "text": (result or {}).get("text", "").strip(),
        "segments": (result or {}).get("segments", []) or [],
        "language": (result or {}).get("language", "pt")
    }

def _atomic_write_json(path: Path, data: dict):
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp_path.replace(path)

def _post_to_nlp_evaluate(document_name: str, correlation_id: str | None = None) -> dict:
    """
    Chama o endpoint /nlp/evaluate do backend com { "document_name": "<arquivo.json>" }.
    """
    headers = {"Content-Type": "application/json"}
    if correlation_id:
        headers["X-Request-Id"] = correlation_id
    payload = {"document_name": document_name}
    resp = requests.post(EVAL_URL, json=payload, headers=headers, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    return resp.json()

def consumer_callback(ch, method, properties, body):
    try:
        payload = json.loads(body)
        message_id   = payload.get("messageId", "sem-id")
        filename     = payload.get("filename")
        content_type = payload.get("contentType")
        size_bytes   = payload.get("sizeBytes")
        duration     = payload.get("durationSeconds", payload.get("duration_seconds"))

        correlation_id = (getattr(properties, "correlation_id", None)
                          or payload.get("correlationId")
                          or message_id)

        print(f"[consumer] Mensagem recebida: id={message_id} file={filename} size={size_bytes}B")

        # 1) Salva áudio temporário
        audio_path = _decode_to_tempfile(payload)
        print(f"[consumer] Áudio salvo em: {audio_path}")

        # 2) Transcreve com Whisper local (worker)
        w = _transcribe_whisper(audio_path)
        text = w.get("text", "")
        segments = w.get("segments", []) or []

        # confianca_media: média de avg_logprob (se disponível)
        avg_logs = [s.get("avg_logprob") for s in segments if isinstance(s.get("avg_logprob"), (int, float))]
        confianca_media = (statistics.fmean(avg_logs) if avg_logs else None)
        total_segmentos = len(segments)

        # 3) Monta JSON da transcrição
        document_name = f"{message_id}.json"
        json_path = TRANSCRICOES_DIR / document_name

        doc = {
            "arquivo": filename,
            "modelo": os.getenv("WHISPER_MODEL_ALIAS", WHISPER_MODEL),  # "turbo" por padrão
            "tipo": content_type,
            "duracao_segundos": float(duration) if duration is not None else None,
            "confianca_media": float(confianca_media) if isinstance(confianca_media, (int, float)) else None,
            "segmentos": int(total_segmentos),
            "texto": text
        }

        # Salva como JSON (legacy)
        _atomic_write_json(json_path, doc)
        print(f"[consumer] JSON salvo em: {json_path}")

        # Insere no Mongo
        if inserir_transcricao:
            try:
                inserir_transcricao({
                    "_id": f"{message_id}.json",
                    **doc,
                    "origem": "queue",
                })
                print(f"[consumer] Documento inserido no Mongo _id={message_id}.json")
            except Exception as e:
                print(f"[consumer] Falha ao inserir Mongo: {e}")

        # Opcional: chamar avaliação via HTTP local (se variável habilitar)
        if os.getenv("CONSUMER_AUTO_EVAL", "1") == "1":
            try:
                conn = http.client.HTTPConnection(os.getenv("EVAL_HOST", "localhost"), int(os.getenv("EVAL_PORT", "8000")), timeout=5)
                payload_eval = json.dumps({"document_name": f"{message_id}.json"})
                headers = {"Content-Type": "application/json"}
                conn.request("POST", "/nlp/evaluate", body=payload_eval, headers=headers)
                resp = conn.getresponse()
                _ = resp.read()
                print(f"[consumer] Avaliação disparada status={resp.status}")
            except Exception as e:
                print(f"[consumer] Erro ao chamar avaliação: {e}")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print("[consumer] Erro ao processar mensagem:", repr(e))
        # NACK sem requeue para não loopar eternamente nessa msg
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    finally:
        # Limpa arquivo temporário se existir
        try:
            if 'audio_path' in locals() and audio_path and os.path.exists(audio_path):
                os.remove(audio_path)
        except Exception:
            pass

def main():
    max_attempts = int(os.getenv("RABBITMQ_CONNECT_RETRIES", "10"))
    delay = float(os.getenv("RABBITMQ_CONNECT_DELAY", "3"))
    attempt = 0
    connection = None
    channel = None
    while attempt < max_attempts:
        attempt += 1
        try:
            print(f"[consumer] Tentando conectar ao RabbitMQ (tentativa {attempt}/{max_attempts})...")
            connection = get_connection()
            channel = get_channel(connection)
            print("[consumer] Conectado ao RabbitMQ.")
            break
        except AMQPConnectionError as e:
            print(f"[consumer] Falha na conexão: {e}. Aguardando {delay}s...")
            time.sleep(delay)
    if not connection or not channel:
        print("[consumer] Não foi possível conectar ao RabbitMQ após retentativas.")
        return

    try:
        channel.queue_declare(queue=QUEUE, durable=True)
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE, on_message_callback=consumer_callback)
        print(f"[*] Waiting for messages on '{QUEUE}'. CTRL+C to exit")
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\n[consumer] Interrompido pelo usuário.")
    except AMQPConnectionError as e:
        print("[consumer] Erro de conexão RabbitMQ durante consumo:", str(e))
    finally:
        try:
            if connection and connection.is_open:
                connection.close()
        except Exception:
            pass

if __name__ == "__main__":
    main()

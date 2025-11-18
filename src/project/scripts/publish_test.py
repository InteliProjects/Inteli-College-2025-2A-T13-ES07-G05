#!/usr/bin/env python
"""Publisher simples de teste para a fila de áudio.
Uso:
  python scripts/publish_test.py caminho/para/arquivo.wav
Ou sem argumento: gera bytes fake.
"""
from __future__ import annotations
import sys, os, base64, json, uuid
from pathlib import Path
from datetime import datetime, timezone
import pika
from dotenv import load_dotenv

load_dotenv()

HOST=os.getenv('RABBITMQ_HOST','localhost')
PORT=int(os.getenv('RABBITMQ_PORT','5672'))
USER=os.getenv('RABBITMQ_USER','guest')
PASS=os.getenv('RABBITMQ_PASS','guest')
QUEUE=os.getenv('RABBITMQ_QUEUE','transcription.audio')

if len(sys.argv) > 1:
    audio_path = Path(sys.argv[1])
    if not audio_path.exists():
        print(f"Arquivo não encontrado: {audio_path}")
        sys.exit(1)
    data = audio_path.read_bytes()
    filename = audio_path.name
    content_type = 'audio/wav' if audio_path.suffix.lower()=='.wav' else 'audio/mpeg'
else:
    data = b'FAKEAUDIO' * 200
    filename = 'fake.wav'
    content_type = 'audio/wav'

msg_id = str(uuid.uuid4())
payload = {
    'messageId': msg_id,
    'filename': filename,
    'contentType': content_type,
    'sizeBytes': len(data),
    'durationSeconds': 1.0,
    'audioContent': base64.b64encode(data).decode('ascii'),
    'createdAt': datetime.now(timezone.utc).isoformat(),
}

credentials = pika.PlainCredentials(USER, PASS)
params = pika.ConnectionParameters(host=HOST, port=PORT, credentials=credentials)
print(f"[publish] Conectando em {HOST}:{PORT} queue={QUEUE} ...")
with pika.BlockingConnection(params) as conn:
    ch = conn.channel()
    ch.queue_declare(queue=QUEUE, durable=True)
    ch.basic_publish(exchange='', routing_key=QUEUE, body=json.dumps(payload).encode('utf-8'))
print('[publish] Mensagem publicada:', msg_id)

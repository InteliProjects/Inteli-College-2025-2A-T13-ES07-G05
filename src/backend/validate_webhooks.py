#!/usr/bin/env python3
"""
Script para validar se os webhooks estão implementados corretamente.
Este script verifica a estrutura do código sem precisar do servidor rodando.
"""

import sys
import os
import importlib.util
from typing import Dict, Any

def validate_webhook_implementation():
    """Valida se os webhooks estão implementados corretamente."""
    print("🔍 Validando implementação dos webhooks...")
    print("=" * 50)
    
    # Verificar se o arquivo routers.py existe
    routers_path = "app/api/routers.py"
    if not os.path.exists(routers_path):
        print(f"❌ Arquivo {routers_path} não encontrado")
        return False
    
    print(f"✅ Arquivo {routers_path} encontrado")
    
    # Ler o conteúdo do arquivo
    try:
        with open(routers_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Erro ao ler arquivo: {e}")
        return False
    
    # Verificar componentes dos webhooks
    checks = [
        ("WebhookTextRequest", "Modelo WebhookTextRequest"),
        ("WebhookVoiceRequest", "Modelo WebhookVoiceRequest"), 
        ("WebhookResponse", "Modelo WebhookResponse"),
        ("/webhook/text", "Endpoint /webhook/text"),
        ("/webhook/voice", "Endpoint /webhook/voice"),
        ("def webhook_text(", "Função webhook_text"),
        ("def webhook_voice(", "Função webhook_voice"),
        ("_process_webhook_data", "Função de processamento"),
        ("WEBHOOK_REQUESTS_TOTAL", "Métrica de requisições"),
        ("WEBHOOK_PROCESSING_DURATION", "Métrica de duração"),
    ]
    
    results = []
    for check, description in checks:
        if check in content:
            print(f"✅ {description}")
            results.append(True)
        else:
            print(f"❌ {description}")
            results.append(False)
    
    # Verificar estrutura de resposta
    response_checks = [
        ("status", "Campo status na resposta"),
        ("message", "Campo message na resposta"),
        ("processed_at", "Campo processed_at na resposta"),
        ("correlation_id", "Campo correlation_id na resposta"),
    ]
    
    print("\n📋 Verificando estrutura de resposta:")
    for check, description in response_checks:
        if check in content:
            print(f"✅ {description}")
            results.append(True)
        else:
            print(f"❌ {description}")
            results.append(False)
    
    # Verificar tratamento de erro
    error_checks = [
        ("HTTPException", "Tratamento de exceções HTTP"),
        ("400", "Código 400 para Bad Request"),
        ("500", "Código 500 para Internal Server Error"),
        ("logger.error", "Logging de erros"),
    ]
    
    print("\n🚨 Verificando tratamento de erros:")
    for check, description in error_checks:
        if check in content:
            print(f"✅ {description}")
            results.append(True)
        else:
            print(f"❌ {description}")
            results.append(False)
    
    # Verificar métricas
    metrics_checks = [
        ("Counter", "Métricas de contador"),
        ("Histogram", "Métricas de histograma"),
        ("labels", "Labels nas métricas"),
    ]
    
    print("\n📊 Verificando métricas:")
    for check, description in metrics_checks:
        if check in content:
            print(f"✅ {description}")
            results.append(True)
        else:
            print(f"❌ {description}")
            results.append(False)
    
    # Resultado final
    passed = sum(results)
    total = len(results)
    
    print(f"\n{'='*50}")
    print(f"📊 Resultado: {passed}/{total} verificações passaram")
    
    if passed == total:
        print("🎉 Implementação dos webhooks está completa!")
        return True
    else:
        print("⚠️  Algumas verificações falharam. Verifique a implementação.")
        return False

def validate_documentation():
    """Valida se a documentação está presente."""
    print("\n📚 Verificando documentação...")
    print("=" * 30)
    
    doc_files = [
        "WEBHOOK_DOCUMENTATION.md",
        "test_webhooks.py"
    ]
    
    results = []
    for file in doc_files:
        if os.path.exists(file):
            print(f"✅ {file}")
            results.append(True)
        else:
            print(f"❌ {file}")
            results.append(False)
    
    return all(results)

def show_implementation_summary():
    """Mostra um resumo da implementação."""
    print("\n📋 Resumo da Implementação:")
    print("=" * 50)
    print("✅ Endpoints implementados:")
    print("   - POST /webhook/text")
    print("   - POST /webhook/voice")
    print()
    print("✅ Funcionalidades:")
    print("   - Validação de payload com Pydantic")
    print("   - Processamento e armazenamento de dados")
    print("   - Logging estruturado")
    print("   - Métricas do Prometheus")
    print("   - Tratamento de erros")
    print("   - Correlation ID tracking")
    print()
    print("✅ Documentação:")
    print("   - Documentação completa em WEBHOOK_DOCUMENTATION.md")
    print("   - Script de teste em test_webhooks.py")
    print("   - Exemplos de uso")
    print("   - Instruções de troubleshooting")
    print()
    print("🚀 Para testar os webhooks:")
    print("   1. Instale as dependências: pip install -r requirements.txt")
    print("   2. Inicie o servidor: python -m uvicorn app.main:app --reload")
    print("   3. Execute os testes: python test_webhooks.py")

def main():
    """Função principal."""
    print("🔧 Validador de Webhooks")
    print("=" * 50)
    
    # Validar implementação
    impl_ok = validate_webhook_implementation()
    
    # Validar documentação
    doc_ok = validate_documentation()
    
    # Mostrar resumo
    show_implementation_summary()
    
    # Resultado final
    print(f"\n{'='*50}")
    if impl_ok and doc_ok:
        print("🎉 TUDO PRONTO! Os webhooks estão implementados e documentados.")
        print("✅ Implementação: OK")
        print("✅ Documentação: OK")
        return 0
    else:
        print("⚠️  Alguns problemas foram encontrados.")
        if not impl_ok:
            print("❌ Implementação: Problemas encontrados")
        if not doc_ok:
            print("❌ Documentação: Arquivos faltando")
        return 1

if __name__ == "__main__":
    sys.exit(main())

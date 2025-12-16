"""
Tests para el router de consultas.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from router import QueryRouter


def test_router_initialization():
    """Test: Router se inicializa correctamente."""
    router = QueryRouter()
    assert router is not None


def test_csv_routing():
    """Test: Consultas de balance van a CSV."""
    router = QueryRouter()
    
    csv_queries = [
        "¿Cuál es el balance de V-12345678?",
        "Consultar mi saldo",
        "Ver balance de cuenta"
    ]
    
    for query in csv_queries:
        assert router.route(query) == "csv"


def test_kb_routing():
    """Test: Consultas bancarias van a KB."""
    router = QueryRouter()
    
    kb_queries = [
        "¿Cómo abrir una cuenta?",
        "Requisitos para tarjeta de crédito",
        "Procedimiento de transferencia"
    ]
    
    for query in kb_queries:
        assert router.route(query) == "kb"


def test_llm_routing():
    """Test: Preguntas generales van a LLM."""
    router = QueryRouter()
    
    llm_queries = [
        "¿Qué es la inflación?",
        "Hola, ¿cómo estás?",
        "Explícame economía"
    ]
    
    for query in llm_queries:
        assert router.route(query) == "llm"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

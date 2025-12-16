"""
Tests automatizados para el sistema de respuesta inteligente.
"""
import sys
import os

# Agregar el directorio app al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from csv_tool import CSVTool
from router import QueryRouter


class TestCSVTool:
    """Tests para la herramienta CSV."""
    
    @pytest.fixture
    def csv_tool(self):
        """Fixture para inicializar CSVTool."""
        csv_path = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "data", 
            "saldos.csv"
        )
        return CSVTool(csv_path)
    
    def test_get_balance_by_id_success(self, csv_tool):
        """Test: obtener balance con ID válido."""
        result = csv_tool.get_balance_by_id("V-12345678")
        
        assert result["status"] == "success"
        assert "nombre" in result
        assert "balance" in result
        assert result["id_cedula"] == "V-12345678"
        assert result["nombre"] == "Juan Pérez"
        assert result["balance"] == 1250.5
    
    def test_get_balance_by_id_not_found(self, csv_tool):
        """Test: ID inexistente debe retornar error."""
        result = csv_tool.get_balance_by_id("V-99999999")
        
        assert result["status"] == "not_found"
        assert "error" in result
    
    def test_get_all_balances(self, csv_tool):
        """Test: obtener todos los balances."""
        result = csv_tool.get_all_balances()
        
        assert isinstance(result, list)
        assert len(result) > 0
        assert "ID_Cedula" in result[0]
        assert "Nombre" in result[0]
        assert "Balance" in result[0]
    
    def test_search_by_name(self, csv_tool):
        """Test: búsqueda por nombre."""
        result = csv_tool.search_by_name("Juan")
        
        assert isinstance(result, list)
        assert len(result) > 0
        assert "Juan" in result[0]["Nombre"]


class TestQueryRouter:
    """Tests para el router de consultas."""
    
    @pytest.fixture
    def router(self):
        """Fixture para inicializar QueryRouter."""
        return QueryRouter()
    
    def test_route_csv_with_cedula(self, router):
        """Test: consulta con cédula debe ir a CSV."""
        queries = [
            "¿Cuál es el balance de V-12345678?",
            "Consultar saldo V-87654321",
            "Balance de la cuenta V-18273645"
        ]
        
        for query in queries:
            assert router.route(query) == "csv"
    
    def test_route_csv_balance_query(self, router):
        """Test: consulta de balance debe ir a CSV."""
        queries = [
            "¿Cuánto dinero tengo?",
            "Ver mi saldo",
            "Mostrar balance de mi cuenta"
        ]
        
        for query in queries:
            assert router.route(query) == "csv"
    
    def test_route_kb_bank_info(self, router):
        """Test: consultas bancarias deben ir a KB."""
        queries = [
            "¿Cómo abrir una cuenta de ahorros?",
            "Requisitos para tarjeta de crédito",
            "Procedimiento para transferencias",
            "Qué necesito para crear una cuenta"
        ]
        
        for query in queries:
            assert router.route(query) == "kb"
    
    def test_route_llm_general(self, router):
        """Test: preguntas generales deben ir a LLM."""
        queries = [
            "¿Qué es la inflación?",
            "Explícame qué es un préstamo",
            "¿Cuál es la capital de Francia?",
            "Hola, ¿cómo estás?"
        ]
        
        for query in queries:
            assert router.route(query) == "llm"
    
    def test_route_with_confidence(self, router):
        """Test: routing con confianza."""
        result = router.route_with_confidence("Balance de V-12345678")
        
        assert "route" in result
        assert "confidence" in result
        assert result["route"] == "csv"
        assert result["confidence"] > 0.5
    
    def test_explain_routing(self, router):
        """Test: explicación del routing."""
        explanation = router.explain_routing("¿Cómo abrir una cuenta?")
        
        assert isinstance(explanation, str)
        assert len(explanation) > 0


class TestIntegration:
    """Tests de integración del sistema completo."""
    
    def test_csv_tool_initialization(self):
        """Test: CSVTool se inicializa correctamente."""
        csv_path = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "data", 
            "saldos.csv"
        )
        tool = CSVTool(csv_path)
        assert tool is not None
        assert tool.df is not None
    
    def test_router_initialization(self):
        """Test: Router se inicializa correctamente."""
        router = QueryRouter()
        assert router is not None
        assert len(router.csv_patterns) > 0
        assert len(router.kb_patterns) > 0


if __name__ == "__main__":
    # Ejecutar tests con pytest
    pytest.main([__file__, "-v", "--tb=short"])

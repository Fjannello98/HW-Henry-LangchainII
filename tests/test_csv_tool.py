"""
Tests para la herramienta CSV.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from csv_tool import CSVTool


@pytest.fixture
def csv_tool():
    """Fixture para CSVTool."""
    csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "saldos.csv")
    return CSVTool(csv_path)


def test_get_balance_valid_id(csv_tool):
    """Test: Obtener balance con ID válido."""
    result = csv_tool.get_balance_by_id("V-12345678")
    
    assert result["status"] == "success"
    assert result["nombre"] == "Juan Pérez"
    assert result["balance"] == 1250.5


def test_get_balance_invalid_id(csv_tool):
    """Test: ID inexistente retorna error."""
    result = csv_tool.get_balance_by_id("V-99999999")
    
    assert result["status"] == "not_found"
    assert "error" in result


def test_get_all_balances(csv_tool):
    """Test: Obtener todos los balances."""
    result = csv_tool.get_all_balances()
    
    assert isinstance(result, list)
    assert len(result) > 0


def test_search_by_name(csv_tool):
    """Test: Búsqueda por nombre."""
    result = csv_tool.search_by_name("María")
    
    assert len(result) > 0
    assert "María" in result[0]["Nombre"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

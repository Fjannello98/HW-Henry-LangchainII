"""
Query Router: Decide automáticamente qué herramienta debe manejar cada consulta.
"""
import re
from typing import Literal, Dict


class QueryRouter:
    """Decides which tool should handle the query."""

    def __init__(self):
        """Inicializa el router con patrones de clasificación."""
        # Patrones para identificar consultas de balance/CSV
        self.csv_patterns = [
            r'\b(balance|saldo|cuenta|dinero|cuanto\s+tengo)\b',
            r'\b(cedula|id|v-\d+)\b',
            r'\b(consultar|ver|mostrar|obtener)\s+(mi|el|la)?\s*(balance|saldo|cuenta)\b'
        ]
        
        # Patrones para base de conocimientos
        self.kb_patterns = [
            r'\b(como|cómo)\s+(abrir|crear|solicitar|hacer|realizar)\b',
            r'\b(transferencia|tarjeta|cuenta|tramite|trámite|documento|requisito)\b',
            r'\b(informacion|información|proceso|procedimiento|paso)\b',
            r'\b(que\s+necesito|qué\s+necesito|cuales\s+son|cuáles\s+son)\b'
        ]
        
        print("✅ Router inicializado")

    def route(self, query: str) -> Literal["csv", "kb", "llm"]:
        """
        Clasifica la consulta y decide qué herramienta usar.
        
        Args:
            query: Consulta del usuario
            
        Returns:
            "csv" para consultas de balance
            "kb" para consultas de base de conocimientos
            "llm" para preguntas generales
        """
        query_lower = query.lower()
        
        # Prioridad 1: CSV (si contiene ID de cédula específico)
        if re.search(r'v-\d{7,9}', query_lower):
            return "csv"
        
        # Prioridad 2: CSV (si menciona balance/saldo con términos de consulta)
        csv_score = sum(
            1 for pattern in self.csv_patterns 
            if re.search(pattern, query_lower, re.IGNORECASE)
        )
        
        # Prioridad 3: Knowledge Base (información bancaria)
        kb_score = sum(
            1 for pattern in self.kb_patterns 
            if re.search(pattern, query_lower, re.IGNORECASE)
        )
        
        # Decisión basada en scores
        if csv_score >= 2:
            return "csv"
        elif kb_score >= 1:
            return "kb"
        elif csv_score > 0:
            return "csv"
        else:
            return "llm"

    def route_with_confidence(self, query: str) -> Dict[str, any]:
        """
        Clasifica con nivel de confianza.
        
        Args:
            query: Consulta del usuario
            
        Returns:
            Diccionario con ruta y confianza
        """
        query_lower = query.lower()
        
        # Calcular scores
        csv_score = sum(
            1 for pattern in self.csv_patterns 
            if re.search(pattern, query_lower, re.IGNORECASE)
        )
        
        kb_score = sum(
            1 for pattern in self.kb_patterns 
            if re.search(pattern, query_lower, re.IGNORECASE)
        )
        
        # Bonus por ID de cédula
        if re.search(r'v-\d{7,9}', query_lower):
            csv_score += 3
        
        # Determinar ruta y confianza
        total = csv_score + kb_score
        
        if csv_score > kb_score:
            route = "csv"
            confidence = csv_score / max(total, 1)
        elif kb_score > csv_score:
            route = "kb"
            confidence = kb_score / max(total, 1)
        else:
            route = "llm"
            confidence = 0.3
        
        return {
            "route": route,
            "confidence": round(confidence, 2),
            "csv_score": csv_score,
            "kb_score": kb_score
        }

    def explain_routing(self, query: str) -> str:
        """
        Explica por qué se eligió una ruta específica.
        
        Args:
            query: Consulta del usuario
            
        Returns:
            Explicación de la decisión
        """
        result = self.route_with_confidence(query)
        
        explanations = {
            "csv": "La consulta parece solicitar información de balance/cuenta desde la base de datos CSV.",
            "kb": "La consulta busca información bancaria general de la base de conocimientos.",
            "llm": "La consulta es una pregunta general que no requiere datos externos."
        }
        
        return f"{explanations[result['route']]} (Confianza: {result['confidence']*100:.0f}%)"

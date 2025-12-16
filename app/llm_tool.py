"""
LLM Tool: Herramienta para responder preguntas generales usando un modelo de lenguaje.
"""
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from typing import Optional


class LLMTool:
    """General-purpose LLM responses."""

    def __init__(self, model: str = "gpt-3.5-turbo", temperature: float = 0.7):
        """
        Inicializa el modelo de lenguaje.
        
        Args:
            model: Nombre del modelo de OpenAI a usar
            temperature: Creatividad de las respuestas (0-1)
        """
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature
        )
        self.system_prompt = """Eres un asistente bancario útil y profesional. 
Respondes preguntas generales de manera clara y concisa. 
Si no sabes algo, lo admites honestamente."""
        
        print(f"✅ LLM inicializado: {model}")

    def answer(self, question: str, context: Optional[str] = None) -> str:
        """
        Responde una pregunta usando el LLM.
        
        Args:
            question: Pregunta del usuario
            context: Contexto adicional opcional
            
        Returns:
            Respuesta generada por el modelo
        """
        messages = [SystemMessage(content=self.system_prompt)]
        
        if context:
            messages.append(HumanMessage(
                content=f"Contexto: {context}\n\nPregunta: {question}"
            ))
        else:
            messages.append(HumanMessage(content=question))
        
        response = self.llm.invoke(messages)
        return response.content

    def answer_with_context(self, question: str, context: str) -> str:
        """
        Responde usando contexto específico (útil para RAG).
        
        Args:
            question: Pregunta del usuario
            context: Información contextual relevante
            
        Returns:
            Respuesta basada en el contexto
        """
        prompt = f"""Basándote en la siguiente información:

{context}

Responde la pregunta: {question}

Respuesta:"""
        
        return self.llm.invoke([HumanMessage(content=prompt)]).content

    def summarize(self, text: str) -> str:
        """
        Resume un texto largo.
        
        Args:
            text: Texto a resumir
            
        Returns:
            Resumen del texto
        """
        prompt = f"Resume el siguiente texto de manera concisa:\n\n{text}"
        return self.llm.invoke([HumanMessage(content=prompt)]).content

    def set_system_prompt(self, prompt: str):
        """
        Actualiza el prompt del sistema.
        
        Args:
            prompt: Nuevo prompt del sistema
        """
        self.system_prompt = prompt

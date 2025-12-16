"""
Main: Orquestador principal del sistema de respuesta inteligente.
"""
import os
import re
from dotenv import load_dotenv, find_dotenv
from csv_tool import CSVTool
from kb_tool import KnowledgeBaseTool
from llm_tool import LLMTool
from router import QueryRouter


# Cargar variables de entorno
_ = load_dotenv(find_dotenv())

# Verificar API Key
if not os.getenv("OPENAI_API_KEY"):
    print("⚠️  Advertencia: OPENAI_API_KEY no encontrada en variables de entorno")


class IntelligentQASystem:
    """Sistema de respuesta inteligente que coordina todas las herramientas."""
    
    def __init__(self):
        """Inicializa el sistema completo."""
        print("\n🚀 Inicializando Sistema de Respuesta Inteligente...")
        print("=" * 60)
        
        # Rutas relativas al proyecto
        base_path = os.path.dirname(os.path.dirname(__file__))
        csv_path = os.path.join(base_path, "data", "saldos.csv")
        kb_path = os.path.join(base_path, "knowledge_base")
        index_path = os.path.join(base_path, "solution", "index")
        
        # Inicializar componentes
        self.csv_tool = CSVTool(csv_path)
        
        # Intentar cargar índice existente, si no, crear nuevo
        try:
            self.kb_tool = KnowledgeBaseTool(index_path=index_path)
        except:
            print("⚠️  Índice FAISS no encontrado, creando nuevo...")
            self.kb_tool = KnowledgeBaseTool(knowledge_base_path=kb_path)
            # Guardar índice para futuro uso
            os.makedirs(index_path, exist_ok=True)
            self.kb_tool.save_index(index_path)
        
        self.llm_tool = LLMTool()
        self.router = QueryRouter()
        
        print("=" * 60)
        print("✅ Sistema listo para responder consultas\n")
    
    def handle_query(self, query: str, verbose: bool = False) -> dict:
        """
        Procesa una consulta y retorna la respuesta apropiada.
        
        Args:
            query: Consulta del usuario
            verbose: Si True, muestra información de debugging
            
        Returns:
            Diccionario con la respuesta y metadatos
        """
        # Determinar ruta
        route_info = self.router.route_with_confidence(query)
        route = route_info["route"]
        
        if verbose:
            print(f"\n🔍 Ruta seleccionada: {route.upper()}")
            print(f"📊 Confianza: {route_info['confidence']*100:.0f}%")
            print(f"📈 Scores - CSV: {route_info['csv_score']}, KB: {route_info['kb_score']}")
        
        try:
            if route == "csv":
                return self._handle_csv_query(query, verbose)
            elif route == "kb":
                return self._handle_kb_query(query, verbose)
            else:
                return self._handle_llm_query(query, verbose)
                
        except Exception as e:
            return {
                "success": False,
                "route": route,
                "error": str(e),
                "response": f"Error al procesar la consulta: {e}"
            }
    
    def _handle_csv_query(self, query: str, verbose: bool) -> dict:
        """Maneja consultas de balance desde CSV."""
        # Extraer ID de cédula del query
        cedula_match = re.search(r'(V-\d{7,9})', query, re.IGNORECASE)
        
        if cedula_match:
            cedula_id = cedula_match.group(1).upper()
            result = self.csv_tool.get_balance_by_id(cedula_id)
            
            if result.get("status") == "success":
                response = f"""✅ Información encontrada:

👤 Titular: {result['nombre']}
🆔 Cédula: {result['id_cedula']}
💰 Balance: ${result['balance']:,.2f}"""
            else:
                response = f"❌ {result['error']}"
            
            return {
                "success": result.get("status") == "success",
                "route": "csv",
                "data": result,
                "response": response
            }
        else:
            # Si no hay cédula, mostrar todos los balances
            all_balances = self.csv_tool.get_all_balances()
            response = "📊 Balances disponibles:\n\n"
            for record in all_balances:
                response += f"• {record['Nombre']} ({record['ID_Cedula']}): ${record['Balance']:,.2f}\n"
            
            return {
                "success": True,
                "route": "csv",
                "data": all_balances,
                "response": response
            }
    
    def _handle_kb_query(self, query: str, verbose: bool) -> dict:
        """Maneja consultas a la base de conocimientos."""
        # Recuperar información relevante
        context = self.kb_tool.query(query, k=3)
        
        if verbose:
            print(f"\n📚 Contexto recuperado:\n{context[:200]}...\n")
        
        # Usar LLM para generar respuesta basada en contexto
        response = self.llm_tool.answer_with_context(query, context)
        
        return {
            "success": True,
            "route": "kb",
            "context": context,
            "response": response
        }
    
    def _handle_llm_query(self, query: str, verbose: bool) -> dict:
        """Maneja preguntas generales con LLM."""
        response = self.llm_tool.answer(query)
        
        return {
            "success": True,
            "route": "llm",
            "response": response
        }
    
    def interactive_mode(self):
        """Modo interactivo por consola."""
        print("\n" + "="*60)
        print("💬 MODO INTERACTIVO - Sistema de Respuesta Inteligente")
        print("="*60)
        print("\nComandos especiales:")
        print("  'salir' o 'exit' - Terminar el programa")
        print("  'verbose' - Activar/desactivar modo verbose")
        print("  'help' - Mostrar esta ayuda")
        print("\nEjemplos de consultas:")
        print("  • ¿Cuál es el balance de V-12345678?")
        print("  • ¿Cómo abrir una cuenta de ahorros?")
        print("  • ¿Qué es la inflación?")
        print("="*60 + "\n")
        
        verbose = False
        
        while True:
            try:
                query = input("\n💬 Tu consulta: ").strip()
                
                if not query:
                    continue
                
                # Comandos especiales
                if query.lower() in ['salir', 'exit', 'quit']:
                    print("\n👋 ¡Hasta luego!")
                    break
                elif query.lower() == 'verbose':
                    verbose = not verbose
                    print(f"{'✅' if verbose else '❌'} Modo verbose: {'activado' if verbose else 'desactivado'}")
                    continue
                elif query.lower() == 'help':
                    print("\n📖 Ayuda:")
                    print("  El sistema puede responder:")
                    print("  1. Consultas de balance (menciona una cédula V-XXXXXXXX)")
                    print("  2. Información bancaria (transferencias, cuentas, tarjetas)")
                    print("  3. Preguntas generales sobre cualquier tema")
                    continue
                
                # Procesar consulta
                result = self.handle_query(query, verbose=verbose)
                
                print(f"\n{result['response']}")
                
                if verbose:
                    print(f"\n[DEBUG] Ruta: {result['route']}, Éxito: {result['success']}")
                    
            except KeyboardInterrupt:
                print("\n\n👋 ¡Hasta luego!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")


def main():
    """Función principal."""
    try:
        system = IntelligentQASystem()
        system.interactive_mode()
    except Exception as e:
        print(f"\n❌ Error fatal al inicializar el sistema: {e}")
        print("\nVerifica que:")
        print("1. OPENAI_API_KEY esté configurada en .env")
        print("2. Los archivos de datos existan (saldos.csv, knowledge_base/)")
        print("3. Las dependencias estén instaladas (pip install -r requirements.txt)")


if __name__ == "__main__":
    main()

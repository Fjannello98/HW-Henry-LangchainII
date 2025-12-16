"""
Interfaz Gráfica con Streamlit para el Sistema de Respuesta Inteligente.
"""
import sys
import os

# Agregar el directorio app al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import streamlit as st
from dotenv import load_dotenv

# Importar después de ajustar el path
try:
    from main import IntelligentQASystem
except ImportError:
    st.error("Error al importar módulos. Asegúrate de que la carpeta 'app' existe.")
    st.stop()


# Configuración de la página
st.set_page_config(
    page_title="Sistema Inteligente QA - LangChain",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Función para inicializar el sistema
@st.cache_resource
def initialize_system():
    """Inicializa el sistema y lo cachea."""
    try:
        load_dotenv()
        return IntelligentQASystem()
    except Exception as e:
        st.error(f"❌ Error al inicializar el sistema: {e}")
        return None


def main():
    """Función principal de la interfaz."""
    
    # Título y descripción
    st.title("🤖 Sistema de Respuesta Inteligente con LangChain")
    st.markdown("""
    Este sistema utiliza IA para responder consultas de manera inteligente, decidiendo automáticamente 
    si debe buscar en:
    - 📊 **Base de datos CSV** (balances por cédula)
    - 📚 **Base de conocimientos** (información bancaria)
    - 🧠 **Modelo de lenguaje** (preguntas generales)
    """)
    
    st.markdown("---")
    
    # Sidebar con información
    with st.sidebar:
        st.header("ℹ️ Información del Sistema")
        
        st.subheader("📝 Ejemplos de consultas:")
        st.markdown("""
        **Consultas de Balance (CSV):**
        - ¿Cuál es el balance de V-12345678?
        - Mostrar saldo de V-87654321
        - Consultar mi cuenta
        
        **Información Bancaria (KB):**
        - ¿Cómo abrir una cuenta de ahorros?
        - Requisitos para tarjeta de crédito
        - Procedimiento de transferencias
        
        **Preguntas Generales (LLM):**
        - ¿Qué es la inflación?
        - Explícame qué es un préstamo
        - ¿Cómo funciona la bolsa de valores?
        """)
        
        st.markdown("---")
        
        # Opciones
        st.subheader("⚙️ Configuración")
        verbose_mode = st.checkbox("Modo verbose (mostrar debug)", value=False)
        show_route_info = st.checkbox("Mostrar información de routing", value=True)
        
        st.markdown("---")
        st.caption("Desarrollado con LangChain, FAISS y Streamlit")
    
    # Área principal
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💬 Consulta")
        query = st.text_input(
            "Escribe tu pregunta aquí:",
            placeholder="Ej: ¿Cuál es el balance de V-12345678?",
            key="query_input"
        )
        
        # Botones
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 3])
        with col_btn1:
            submit_button = st.button("🚀 Enviar", type="primary", use_container_width=True)
        with col_btn2:
            clear_button = st.button("🗑️ Limpiar", use_container_width=True)
    
    with col2:
        st.subheader("📊 Estado del Sistema")
        
        # Inicializar sistema
        system = initialize_system()
        
        if system:
            st.success("✅ Sistema inicializado")
            st.metric("Estado", "Operativo", delta="100%")
        else:
            st.error("❌ Sistema no disponible")
            st.metric("Estado", "Error", delta="-100%")
    
    # Procesamiento de consulta
    if clear_button:
        st.rerun()
    
    if submit_button and query:
        if not system:
            st.error("❌ El sistema no está inicializado. Verifica la configuración.")
            st.stop()
        
        with st.spinner("🔍 Procesando consulta..."):
            try:
                # Procesar consulta
                result = system.handle_query(query, verbose=verbose_mode)
                
                # Mostrar información de routing
                if show_route_info:
                    st.markdown("---")
                    st.subheader("🎯 Información de Routing")
                    
                    col_r1, col_r2, col_r3 = st.columns(3)
                    
                    with col_r1:
                        route_emoji = {
                            "csv": "📊",
                            "kb": "📚",
                            "llm": "🧠"
                        }
                        route_name = {
                            "csv": "Base de Datos CSV",
                            "kb": "Base de Conocimientos",
                            "llm": "Modelo de Lenguaje"
                        }
                        st.metric(
                            "Ruta seleccionada",
                            f"{route_emoji.get(result['route'], '❓')} {route_name.get(result['route'], 'Desconocido')}"
                        )
                    
                    with col_r2:
                        status_icon = "✅" if result['success'] else "❌"
                        st.metric("Estado", f"{status_icon} {'Éxito' if result['success'] else 'Error'}")
                    
                    with col_r3:
                        if verbose_mode:
                            st.metric("Modo", "🔍 Verbose")
                
                # Mostrar respuesta
                st.markdown("---")
                st.subheader("💡 Respuesta")
                
                if result['success']:
                    # Respuesta exitosa
                    st.success(result['response'])
                    
                    # Información adicional según la ruta
                    if result['route'] == 'csv' and 'data' in result:
                        with st.expander("📋 Ver datos completos"):
                            st.json(result['data'])
                    
                    elif result['route'] == 'kb' and 'context' in result and verbose_mode:
                        with st.expander("📚 Ver contexto recuperado"):
                            st.text(result['context'])
                else:
                    # Error
                    st.error(result['response'])
                    if 'error' in result:
                        with st.expander("🔍 Detalles del error"):
                            st.code(result['error'])
                
                # Información de debug
                if verbose_mode:
                    st.markdown("---")
                    with st.expander("🐛 Información de Debug"):
                        st.json(result)
                        
            except Exception as e:
                st.error(f"❌ Error al procesar la consulta: {e}")
                if verbose_mode:
                    st.exception(e)
    
    elif submit_button and not query:
        st.warning("⚠️ Por favor, escribe una consulta antes de enviar.")
    
    # Historial (opcional)
    st.markdown("---")
    with st.expander("📜 Historial de consultas (en desarrollo)"):
        st.info("Esta funcionalidad estará disponible próximamente.")
        st.caption("Aquí se mostrarán las consultas previas y sus respuestas.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center'>
        <p>Sistema de Respuesta Inteligente v1.0 | Powered by LangChain, FAISS & Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

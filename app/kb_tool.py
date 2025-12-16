"""
Knowledge Base Tool: Búsqueda semántica sobre base de conocimientos usando FAISS.
"""
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
import os
from typing import List


class KnowledgeBaseTool:
    """Semantic search over a knowledge base using FAISS."""

    def __init__(self, knowledge_base_path: str = None, index_path: str = None):
        """
        Inicializa la herramienta de base de conocimientos.
        
        Args:
            knowledge_base_path: Ruta a la carpeta con archivos de texto
            index_path: Ruta al índice FAISS pre-existente
        """
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        if index_path and os.path.exists(index_path):
            # Cargar índice existente
            print(f"📚 Cargando índice FAISS desde: {index_path}")
            self.db = FAISS.load_local(
                index_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        elif knowledge_base_path:
            # Crear nuevo índice desde archivos
            print(f"📚 Creando índice desde: {knowledge_base_path}")
            documents = self._load_documents(knowledge_base_path)
            self.db = FAISS.from_documents(documents, self.embeddings)
        else:
            raise ValueError("Debe proporcionar knowledge_base_path o index_path")
        
        print("✅ Base de conocimientos inicializada")

    def _load_documents(self, path: str) -> List[Document]:
        """
        Carga documentos desde archivos de texto.
        
        Args:
            path: Ruta a carpeta con archivos .txt
            
        Returns:
            Lista de documentos procesados
        """
        documents = []
        
        if os.path.isdir(path):
            # Cargar todos los archivos .txt de la carpeta
            for filename in os.listdir(path):
                if filename.endswith('.txt'):
                    filepath = os.path.join(path, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        text = f.read()
                        documents.append(Document(
                            page_content=text,
                            metadata={"source": filename}
                        ))
        elif os.path.isfile(path):
            # Cargar un solo archivo
            with open(path, 'r', encoding='utf-8') as f:
                text = f.read()
                documents.append(Document(page_content=text))
        
        # Dividir documentos en chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        split_docs = text_splitter.split_documents(documents)
        print(f"📄 Cargados {len(split_docs)} chunks de texto")
        
        return split_docs

    def query(self, question: str, k: int = 3) -> str:
        """
        Realiza una búsqueda semántica en la base de conocimientos.
        
        Args:
            question: Pregunta del usuario
            k: Número de documentos relevantes a recuperar
            
        Returns:
            Texto concatenado de los documentos más relevantes
        """
        docs = self.db.similarity_search(question, k=k)
        
        if not docs:
            return "No se encontró información relevante en la base de conocimientos."
        
        # Concatenar resultados con separadores
        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get('source', 'desconocido')
            results.append(f"[Fuente {i}: {source}]\n{doc.page_content}")
        
        return "\n\n---\n\n".join(results)

    def query_with_score(self, question: str, k: int = 3) -> List[tuple]:
        """
        Búsqueda con scores de similitud.
        
        Args:
            question: Pregunta del usuario
            k: Número de resultados
            
        Returns:
            Lista de tuplas (documento, score)
        """
        return self.db.similarity_search_with_score(question, k=k)

    def save_index(self, path: str):
        """
        Guarda el índice FAISS en disco.
        
        Args:
            path: Ruta donde guardar el índice
        """
        self.db.save_local(path)
        print(f"💾 Índice guardado en: {path}")

"""
CSV Tool: Herramienta para extraer información de balances desde CSV por ID de cédula.
"""
import pandas as pd
from typing import Dict, Union


class CSVTool:
    """Tool to extract balance information from CSV by ID."""

    def __init__(self, csv_path: str):
        """
        Inicializa la herramienta CSV.
        
        Args:
            csv_path: Ruta al archivo CSV con los balances
        """
        self.csv_path = csv_path
        try:
            self.df = pd.read_csv(csv_path)
            print(f"✅ CSV cargado exitosamente: {len(self.df)} registros")
        except Exception as e:
            raise Exception(f"Error al cargar CSV: {e}")

    def get_balance_by_id(self, cedula_id: str) -> Dict[str, Union[str, float]]:
        """
        Obtiene el balance de una cuenta específica por ID de cédula.
        
        Args:
            cedula_id: ID de cédula (ej: "V-12345678")
            
        Returns:
            Diccionario con la información del usuario o error si no existe
        """
        result = self.df[self.df['ID_Cedula'] == cedula_id]
        
        if result.empty:
            return {
                "error": f"ID de cédula {cedula_id} no encontrado en el sistema",
                "status": "not_found"
            }
        
        record = result.to_dict(orient="records")[0]
        return {
            "id_cedula": record['ID_Cedula'],
            "nombre": record['Nombre'],
            "balance": record['Balance'],
            "status": "success"
        }

    def get_all_balances(self) -> list:
        """
        Obtiene todos los balances disponibles.
        
        Returns:
            Lista de diccionarios con todos los registros
        """
        return self.df.to_dict(orient="records")

    def search_by_name(self, name: str) -> list:
        """
        Busca usuarios por nombre (búsqueda parcial).
        
        Args:
            name: Nombre o parte del nombre a buscar
            
        Returns:
            Lista de registros que coinciden con el nombre
        """
        matches = self.df[self.df['Nombre'].str.contains(name, case=False, na=False)]
        return matches.to_dict(orient="records")

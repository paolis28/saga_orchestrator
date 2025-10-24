from pymongo import MongoClient
from typing import Optional
import os

class MongoDBClient:
    """
    Cliente singleton para conexión a MongoDB.
    Maneja la conexión a la base de datos.
    """
    _instance: Optional['MongoDBClient'] = None
    _client: Optional[MongoClient] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            # Configuración de conexión a MongoDB
            mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
            self._client = MongoClient(mongo_uri)
            self.db = self._client['food_delivery']  # Base de datos principal
    
    def get_database(self):
        """Retorna la instancia de la base de datos"""
        return self.db
    
    def close(self):
        """Cierra la conexión a MongoDB"""
        if self._client:
            self._client.close()
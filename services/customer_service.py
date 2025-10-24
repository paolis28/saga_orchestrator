from database.mongo_client import MongoDBClient
from typing import Optional, Dict

class CustomerService:
    """
    Servicio que valida y maneja información de clientes.
    """
    
    def __init__(self):
        self.db = MongoDBClient().get_database()
        self.customers_collection = self.db['customers']
    
    def validate_customer(self, customer_id: str) -> bool:
        """Valida que el cliente existe y está activo"""
        customer = self.customers_collection.find_one({'customer_id': customer_id})
        if customer and customer.get('active', True):
            print(f"✅ Cliente {customer_id} validado")
            return True
        print(f"❌ Cliente {customer_id} no válido")
        return False
    
    def get_customer_info(self, customer_id: str) -> Optional[Dict]:
        """Obtiene información del cliente"""
        return self.customers_collection.find_one({'customer_id': customer_id})
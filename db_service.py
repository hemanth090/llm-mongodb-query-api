"""
Database Service - MongoDB READ-ONLY operations.
No INSERT, UPDATE, DELETE, or DROP operations.
"""

import os
from typing import Dict, Any, List, Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
from dotenv import load_dotenv

load_dotenv()


class DatabaseService:
    """Read-only MongoDB service."""
    
    COLLECTIONS = ["advice", "holdings", "transactions", "clients"]
    
    def __init__(self):
        self._client: Optional[MongoClient] = None
        self._db = None
        self.mongodb_uri = os.getenv("MONGODB_URI")
        self.database_name = os.getenv("DATABASE_NAME", "finhub")
    
    def connect(self) -> bool:
        """Connect to MongoDB Atlas."""
        try:
            if not self.mongodb_uri:
                raise ValueError("MONGODB_URI not set")
            
            # Add SSL options for cloud deployment
            uri = self.mongodb_uri
            if "?" in uri:
                uri += "&tls=true&tlsAllowInvalidCertificates=true"
            else:
                uri += "?tls=true&tlsAllowInvalidCertificates=true"
            
            self._client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            self._client.admin.command('ping')
            self._db = self._client[self.database_name]
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        """Close connection."""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
    
    def is_connected(self) -> bool:
        """Check if connected."""
        if not self._client:
            return False
        try:
            self._client.admin.command('ping')
            return True
        except:
            return False
    
    def find(self, collection: str, query: Dict[str, Any], limit: int = 20) -> List[Dict[str, Any]]:
        """Find documents matching query. READ-ONLY."""
        if collection not in self.COLLECTIONS:
            raise ValueError(f"Invalid collection: {collection}")
        if self._db is None:
            raise ConnectionError("Not connected")
        
        try:
            cursor = self._db[collection].find(query, {"_id": 0}).limit(min(limit, 100))
            return list(cursor)
        except OperationFailure as e:
            raise Exception(f"Query failed: {e}")
    
    def count(self, collection: str, query: Dict[str, Any]) -> int:
        """Count matching documents. READ-ONLY."""
        if collection not in self.COLLECTIONS:
            raise ValueError(f"Invalid collection: {collection}")
        if self._db is None:
            raise ConnectionError("Not connected")
        return self._db[collection].count_documents(query)


# Singleton
_db_service: Optional[DatabaseService] = None

def get_db_service() -> DatabaseService:
    """Get database service instance."""
    global _db_service
    if _db_service is None:
        _db_service = DatabaseService()
    return _db_service

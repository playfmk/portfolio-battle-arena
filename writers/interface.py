"""
Abstract base class for data writers
Ensures consistent interface across different writing strategies
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class DataWriterInterface(ABC):
    """
    Base interface that all data writers must implement
    """
    
    @abstractmethod
    async def write_data(self, records: List[Dict[str, Any]], table_name: str) -> Dict[str, Any]:
        """
        Write records to the specified Delta table
        
        Args:
            records: List of record dictionaries to write
            table_name: Full table name (catalog.schema.table)
            
        Returns:
            Dictionary with write results and metadata
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if this writer is available and properly configured
        
        Returns:
            True if writer can be used, False otherwise
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Get the name of this writer
        
        Returns:
            Human-readable writer name
        """
        pass

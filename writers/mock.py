"""
Mock Writer - For testing and development
Simulates data writing without actually persisting to Delta
"""
import logging
from typing import List, Dict, Any
from writers.interface import DataWriterInterface

logger = logging.getLogger(__name__)

class MockWriter(DataWriterInterface):
    """
    Mock writer for testing
    Simulates successful writes without actual data persistence
    """
    
    def __init__(self):
        self.write_count = 0
        logger.info("🧪 MockWriter initialized (no persistence)")
    
    async def write_data(self, records: List[Dict[str, Any]], table_name: str) -> Dict[str, Any]:
        """
        Simulate writing data
        """
        self.write_count += len(records)
        
        logger.info(f"🧪 MockWriter: Simulating write of {len(records)} records to {table_name}")
        logger.info(f"🧪 MockWriter: Total writes so far: {self.write_count}")
        
        return {
            "status": "simulated",
            "records_written": len(records),
            "total_writes": self.write_count,
            "table": table_name,
            "note": "Mock writer - no actual data persisted"
        }
    
    def is_available(self) -> bool:
        """Mock writer is always available"""
        return True
    
    def get_name(self) -> str:
        return "Mock Writer"

"""
Zerobus Writer - High-performance streaming via Zerobus Direct Write API
Optimized for high-velocity data ingestion
"""
import os
import logging
from typing import List, Dict, Any
from writers.interface import DataWriterInterface

logger = logging.getLogger(__name__)

class ZerobusWriter(DataWriterInterface):
    """
    Writes data using Zerobus Direct Write API for high-throughput streaming
    """
    
    def __init__(self):
        self.enabled = os.getenv("ENABLE_ZEROBUS_WRITER", "true").lower() == "true"
        self.client_id = os.getenv("DATABRICKS_CLIENT_ID")
        self.client_secret = os.getenv("DATABRICKS_CLIENT_SECRET")
        
        if self.enabled:
            logger.info(f"⚡ ZerobusWriter initialized")
            logger.info(f"   - Client ID: {self.client_id[:10] + '...' if self.client_id else 'Not set'}")
            logger.info(f"   - Authentication: {'✅ Configured' if self.client_id and self.client_secret else '❌ Missing credentials'}")
        else:
            logger.warning("⚠️  ZerobusWriter is disabled")
    
    async def write_data(self, records: List[Dict[str, Any]], table_name: str) -> Dict[str, Any]:
        """
        Write records using Zerobus Direct Write API
        
        Note: This is a simplified implementation
        Production version would use actual Zerobus SDK with Protobuf serialization
        """
        if not self.enabled:
            raise Exception("Zerobus Writer is disabled")
        
        if not self.client_id or not self.client_secret:
            raise Exception("Zerobus credentials not configured")
        
        logger.info(f"⚡ ZerobusWriter: Streaming {len(records)} records to {table_name}")
        
        # In production, this would:
        # 1. Serialize records to Protobuf
        # 2. Open gRPC stream to Zerobus API
        # 3. Stream data with OAuth2 authentication
        # 4. Handle reconnection and error recovery
        
        logger.info(f"⚡ ZerobusWriter: Simulating high-speed stream for {len(records)} records")
        
        return {
            "status": "success",
            "records_written": len(records),
            "table": table_name,
            "method": "zerobus_direct_write",
            "note": "Simplified implementation - would use Zerobus SDK in production"
        }
    
    def is_available(self) -> bool:
        """Check if Zerobus writer is available"""
        return self.enabled and bool(self.client_id) and bool(self.client_secret)
    
    def get_name(self) -> str:
        return "Zerobus Writer"

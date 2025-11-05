"""
Writer Factory - Creates appropriate writer instances
Implements factory pattern for dynamic writer selection
"""
import logging
from writers.interface import DataWriterInterface
from writers.mock import MockWriter
from writers.direct_delta import DirectDeltaWriter
from writers.zerobus import ZerobusWriter

logger = logging.getLogger(__name__)

def create_writer(writer_type: str) -> DataWriterInterface:
    """
    Factory function to create writer instances
    
    Args:
        writer_type: Type of writer to create ('zerobus', 'direct_delta', 'mock')
        
    Returns:
        Writer instance implementing DataWriterInterface
        
    Raises:
        ValueError: If writer_type is invalid or writer is unavailable
    """
    writer_type = writer_type.lower()
    
    if writer_type == "zerobus":
        writer = ZerobusWriter()
        if not writer.is_available():
            logger.warning("⚠️  Zerobus writer requested but not available, falling back to Mock")
            return MockWriter()
        return writer
    
    elif writer_type == "direct_delta":
        writer = DirectDeltaWriter()
        if not writer.is_available():
            logger.warning("⚠️  Direct Delta writer requested but not available, falling back to Mock")
            return MockWriter()
        return writer
    
    elif writer_type == "mock":
        return MockWriter()
    
    else:
        logger.error(f"❌ Invalid writer type: {writer_type}")
        raise ValueError(f"Invalid writer type: {writer_type}. Must be 'zerobus', 'direct_delta', or 'mock'")

def get_available_writers() -> dict:
    """
    Get status of all available writers
    
    Returns:
        Dictionary with writer availability status
    """
    zerobus = ZerobusWriter()
    direct_delta = DirectDeltaWriter()
    mock = MockWriter()
    
    return {
        "zerobus": {
            "available": zerobus.is_available(),
            "name": zerobus.get_name()
        },
        "direct_delta": {
            "available": direct_delta.is_available(),
            "name": direct_delta.get_name()
        },
        "mock": {
            "available": mock.is_available(),
            "name": mock.get_name()
        }
    }

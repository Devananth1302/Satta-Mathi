"""Upload legal data to ChromaDB"""

import asyncio
import json
import logging
import sys
from pathlib import Path

# Fix the import path - add parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.rag_service import rag_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_bns_sections():
    """Load BNS sections from JSON file"""
    json_path = Path(__file__).parent.parent / "data" / "bns_sections.json"
    
    if not json_path.exists():
        logger.error(f"❌ File not found: {json_path}")
        raise FileNotFoundError(f"bns_sections.json not found at {json_path}")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        sections = json.load(f)
    
    logger.info(f"📚 Loaded {len(sections)} sections from JSON")
    return sections


async def upload_sample_data():
    """Upload BNS sections to ChromaDB"""
    try:
        # Initialize ChromaDB
        await rag_service.initialize()
        logger.info("✅ ChromaDB initialized")
        
        # Load sections
        sections = load_bns_sections()
        
        # Upload each section
        logger.info(f"📚 Uploading {len(sections)} legal sections...")
        for section in sections:
            await rag_service.add_legal_document(
                section_id=section['id'],
                content=section['content'],
                metadata={
                    'title': section['title'],
                    'section': section['section'],
                    'category': section['category'],
                    'penalties': section['penalties']
                }
            )
        
        # Get stats
        stats = await rag_service.get_stats()
        logger.info(f"✅ Upload complete! Stats: {stats}")
        print(f"\n📊 Database Stats:")
        print(f"   - Document Count: {stats.get('document_count', 0)}")
        print(f"   - Collection: {stats.get('collection_name', 'N/A')}")
        print(f"\n✅ Database is ready!\n")
        
    except Exception as e:
        logger.error(f"❌ Error uploading data: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(upload_sample_data())

from fastapi import FastAPI

from couchbase_client import CouchbaseClient

from ..conf.couchbase import get_couchbase_conf
from ..utils.log import get_logger

logger = get_logger(__name__)

async def init(app: FastAPI):
    """Initialize Couchbase client and collections."""
    logger.info("Initializing Couchbase client...")
    couchbase_config = get_couchbase_conf()
    app.state.couchbase_client = CouchbaseClient(couchbase_config)
    await app.state.couchbase_client.init_connection()
    logger.info("Couchbase client connected successfully")

    # Initialize collections if they exist
    try:
        from ..couchbase.collections import COLLECTIONS
        logger.info(f"Initializing {len(COLLECTIONS)} Couchbase collection(s)...")
        for Collection in COLLECTIONS:
            await Collection(app.state.couchbase_client).initialize()
        logger.info("All Couchbase collections initialized successfully")
    except ImportError:
        # No collections module yet, that's fine
        logger.info("No Couchbase collections found. You can add collections using the add-couchbase-collection tool.")

async def deinit(app: FastAPI):
    """Close Couchbase client connection."""
    logger.info("Closing Couchbase client connection...")
    await app.state.couchbase_client.close()
    logger.info("Couchbase client connection closed")

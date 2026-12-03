import pymongo
from pymongo.errors import ConnectionFailure, PyMongoError
from src.config import MONGO_URI, MONGO_DB_NAME
from src.logger import logger

class MongoDBClient:
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDBClient, cls).__new__(cls)
            cls._instance._connect()
        return cls._instance

    def _connect(self):
        try:
            self._client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # Trigger a ping to ensure connection is valid
            self._client.admin.command('ping')
            logger.info("MongoDB connected")
            self._db = self._client[MONGO_DB_NAME]
            
            # Ensure unique index on original_url
            self._db.articles.create_index("original_url", unique=True)
            
        except ConnectionFailure as e:
            logger.error(f"MongoDB connection failed: {e}")
            self._client = None
            self._db = None
        except PyMongoError as e:
            logger.error(f"MongoDB error during connection: {e}")
            self._client = None
            self._db = None

    @property
    def articles(self):
        if self._db is not None:
            return self._db.articles
        return None

# Singleton instance
_mongo = MongoDBClient()

def article_exists(url: str) -> bool:
    """Checks if an article with the given original_url already exists in the database."""
    if _mongo.articles is None:
        logger.warning("MongoDB not connected. Falling back to article_exists=False.")
        return False
        
    try:
        exists = _mongo.articles.count_documents({"original_url": url}, limit=1) > 0
        if exists:
            logger.info("Article exists")
        return exists
    except PyMongoError as e:
        logger.error(f"MongoDB error checking article existence: {e}")
        return False

def get_article(url: str) -> dict | None:
    """Retrieves an article document by its original_url."""
    if _mongo.articles is None:
        return None
        
    try:
        return _mongo.articles.find_one({"original_url": url})
    except PyMongoError as e:
        logger.error(f"MongoDB error retrieving article: {e}")
        return None

def save_article(document: dict) -> bool:
    """Saves a fully constructed article document to the database. Returns True if inserted, False otherwise."""
    if _mongo.articles is None:
        logger.warning("MongoDB not connected. Skipping save.")
        return False
        
    try:
        _mongo.articles.insert_one(document)
        logger.info("Article saved")
        return True
    except pymongo.errors.DuplicateKeyError:
        logger.info("Article exists") # Safety catch for race conditions
        return False
    except PyMongoError as e:
        logger.error(f"MongoDB error saving article: {e}")
        return False

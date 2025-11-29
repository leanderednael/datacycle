import logging
import os

ENV = os.getenv("ENV", "prod")

log_level = "DEBUG" if ENV == "dev" or ENV == "test" else "INFO"
logging.basicConfig(
    level=getattr(logging, log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
logger.info(f"Logging initialized at {log_level} level in {ENV} environment\n")

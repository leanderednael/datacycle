import functools
import pprint

from src.utils.logging import logger


def log_labels(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        try:
            if isinstance(result, (list, tuple)):
                labels = [
                    (
                        obj["skos:prefLabel"]
                        if "skos:prefLabel" in obj
                        else obj["name"] if "name" in obj else None
                    )
                    for obj in result
                ]
                logger.info(pprint.pformat(labels))
        except Exception:
            logger.exception("Failed to extract/log labels")
        return result

    return wrapper

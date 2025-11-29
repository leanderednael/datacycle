import datetime
import functools
import json
import os
import pathlib

from src.utils.logging import logger
from src.utils.paths import build_local_data_path

CACHE_TTL = int(os.getenv("CACHE_TTL", 1))


def cache(max_age_days: int = CACHE_TTL):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(slug, *args, **kwargs):
            path = build_local_data_path(f"{slug}.json")

            if not path.exists() or cache_is_stale(path, max_age_days=max_age_days):
                if path.parent:
                    try:
                        path.parent.mkdir(parents=True, exist_ok=True)
                    except OSError:
                        logger.exception(
                            "Failed to create cache directory %s", path.parent
                        )
                        raise
                result = func(slug, *args, **kwargs)
                if result:
                    with open(path, "w") as f:
                        json.dump(result, f, indent=2)
                return result

            logger.info("Using cached %s (younger than %d day(s))", path, max_age_days)
            with open(path, "r") as f:
                return json.load(f)

        return wrapper

    return decorator


def cache_is_stale(path: str | pathlib.Path, max_age_days: int) -> bool:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return True
    return (
        datetime.datetime.now() - datetime.datetime.fromtimestamp(mtime)
    ) > datetime.timedelta(days=max_age_days)

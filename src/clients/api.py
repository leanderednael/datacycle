"""
TODO: Options for optimising performance (https://hub.datacycle.cloud/docs/api/contents/performance)

"section": {"meta": 0}
"""

import os
from typing import Optional

import requests

from src.decorators.cache import cache
from src.decorators.logging import log_labels
from src.utils.logging import logger

MY_ACCESS_TOKEN = os.getenv("MY_ACCESS_TOKEN")
MY_DATACYCLE_URL = os.getenv("MY_DATACYCLE_URL")


@log_labels
@cache()
def fetch(slug, *, api_version: int = 4) -> list[dict]:
    """Fetches all items from a given endpoint slug.

    Uses pagination to retrieve all items.

    Results are cached.

    :param slug: Endpoint slug
    :param api_version: API version, defaults to 4
    :return: List of dictionaries representing the fetched items
    """
    items = []

    i = pages = 1
    while i <= pages:
        try:
            res = requests.get(
                f"https://{MY_DATACYCLE_URL}/api/v{api_version}/{slug}",
                params={
                    "token": MY_ACCESS_TOKEN,
                    "page[size]": 25,
                    "page[number]": i,
                },
                timeout=10,
            )
            res.raise_for_status()
            body = res.json()
            data = body.get("@graph", [])
            logger.debug("Fetched %d items on page %d", len(data), i)
            items.extend(data)
            pages = body.get("meta", {}).get("pages")
        except requests.RequestException:
            logger.exception("Failed to fetch items on page %d", i)
        i += 1

    return items


@log_labels
def query(
    slug, query_params: dict, *, api_version: int = 4, page_limit: Optional[int] = None
) -> list[dict]:
    """Queries items from a given endpoint slug with specific query parameters.

    Uses pagination to retrieve all items, by referring to the "next" link at each step - which is better for performance (https://hub.datacycle.cloud/docs/api/contents/performance).

    Results are not cached.

    :param slug: Endpoint slug
    :param query_params: Dictionary of query parameters
    :param api_version: API version, defaults to 4
    :return: List of dictionaries representing the queried items
    """
    items: list[dict] = []

    url = f"https://{MY_DATACYCLE_URL}/api/v{api_version}/{slug}"
    payload = {
        **(query_params or {}),
        "page": {"size": 25, "number": 1},
        "token": MY_ACCESS_TOKEN,
    }
    i = pages = 1
    while i <= pages and (page_limit is None or i <= page_limit):
        payload["page"]["number"] = i
        try:
            res = requests.post(url, json=payload, timeout=10)
            res.raise_for_status()
            body = res.json()
            data = body.get("@graph", [])
            logger.debug("Fetched %d items for query %s", len(data), query_params)
            items.extend(data)
            pages = body.get("meta", {}).get("pages")
        except requests.RequestException:
            logger.exception("Failed to fetch items for query %s", query_params)
        i += 1

    return items


def count(slug, query_params: dict, *, api_version: int = 4) -> int:
    """Counts items from a given endpoint slug with specific query parameters.

    :param slug: Endpoint slug
    :param query_params: Dictionary of query parameters
    :param api_version: API version, defaults to 4
    :return: Count of items matching the query
    """
    count = 0

    url = f"https://{MY_DATACYCLE_URL}/api/v{api_version}/{slug}"
    payload = {
        **(query_params or {}),
        "page": {"size": 1, "number": 1},
        "token": MY_ACCESS_TOKEN,
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        res.raise_for_status()
        body = res.json()
        count = body.get("meta", {}).get("total", 0)
        logger.debug("Counted %d items for query %s", count, query_params)
    except requests.RequestException:
        logger.exception("Failed to count items for query %s", query_params)

    return count

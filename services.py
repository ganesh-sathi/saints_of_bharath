"""Application services for saint and composition discovery."""

import re

from db import get_all_saints, get_compositions, init_db

SEARCH_INTENT_WORDS = {
    "all",
    "are",
    "by",
    "composition",
    "compositions",
    "find",
    "get",
    "in",
    "kriti",
    "kritis",
    "krithi",
    "krithis",
    "list",
    "me",
    "of",
    "popular",
    "raga",
    "ragas",
    "show",
    "song",
    "songs",
    "saint",
    "the",
    "works",
}


def initialize_catalog():
    """Create the database and seed it from the available JSON catalog."""
    init_db()


def list_saints():
    """Return all saints available for filtering."""
    return get_all_saints()


def find_saint(saints, name):
    """Find a saint by its display name."""
    return next((saint for saint in saints if saint["name"] == name), None)


def search_compositions(query="", saint_id=None):
    """Interpret a natural-language request and search the catalog."""
    saints = list_saints()
    normalized_query = query.casefold()
    matched_saint = next(
        (
            saint
            for saint in sorted(saints, key=lambda item: len(item["name"]), reverse=True)
            if re.search(
                rf"(?<!\w){re.escape(saint['name'].casefold())}(?!\w)",
                normalized_query,
            )
        ),
        None,
    )

    if matched_saint:
        saint_id = matched_saint["id"]
        normalized_query = re.sub(
            rf"(?<!\w){re.escape(matched_saint['name'].casefold())}(?!\w)",
            " ",
            normalized_query,
        )

    search_terms = [
        term
        for term in re.findall(r"\w+", normalized_query)
        if term not in SEARCH_INTENT_WORDS
    ]
    return get_compositions(
        saint_id=saint_id,
        search_query=" ".join(search_terms),
        raga_query=(
            " ".join(search_terms)
            if re.search(r"\bragas?\b", normalized_query)
            else ""
        ),
    )


def get_popular_compositions(saint_id=None):
    """Return all compositions, optionally limited to a saint."""
    return search_compositions(saint_id=saint_id)

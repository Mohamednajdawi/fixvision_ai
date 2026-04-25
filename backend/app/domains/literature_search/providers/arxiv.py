from __future__ import annotations

import xml.etree.ElementTree as ET

import httpx

from .base import SearchProvider, SearchResult

_BASE_URL = "http://export.arxiv.org/api/query"
_NS = {"atom": "http://www.w3.org/2005/Atom"}


class ArXivProvider(SearchProvider):
    async def search(self, query: str, limit: int) -> list[SearchResult]:
        params = {
            "search_query": f"all:{query}",
            "max_results": limit,
            "sortBy": "relevance",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(_BASE_URL, params=params)
            response.raise_for_status()
        root = ET.fromstring(response.text)
        results = []
        for entry in root.findall("atom:entry", _NS):
            title_el = entry.find("atom:title", _NS)
            summary_el = entry.find("atom:summary", _NS)
            id_el = entry.find("atom:id", _NS)
            published_el = entry.find("atom:published", _NS)
            authors = [
                a.find("atom:name", _NS).text
                for a in entry.findall("atom:author", _NS)
                if a.find("atom:name", _NS) is not None
            ]
            year = int(published_el.text[:4]) if published_el is not None else None
            results.append(
                SearchResult(
                    title=(title_el.text or "").strip() if title_el is not None else "",
                    authors=authors,
                    abstract=(summary_el.text or "").strip() if summary_el is not None else "",
                    url=id_el.text or "" if id_el is not None else "",
                    source="arxiv",
                    year=year,
                )
            )
        return results

from __future__ import annotations

import httpx

from .base import SearchProvider, SearchResult

_BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
_FIELDS = "paperId,title,authors,abstract,externalIds,year"


class SemanticScholarProvider(SearchProvider):
    def __init__(self, api_key: str = "") -> None:
        self._api_key = api_key

    async def search(self, query: str, limit: int) -> list[SearchResult]:
        headers = {"x-api-key": self._api_key} if self._api_key else {}
        params = {"query": query, "limit": limit, "fields": _FIELDS}
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(_BASE_URL, params=params, headers=headers)
            response.raise_for_status()
        data = response.json().get("data", [])
        results = []
        for paper in data:
            doi = (paper.get("externalIds") or {}).get("DOI", "")
            url = (
                f"https://doi.org/{doi}"
                if doi
                else f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}"
            )
            results.append(
                SearchResult(
                    title=paper.get("title") or "",
                    authors=[a["name"] for a in paper.get("authors", [])],
                    abstract=paper.get("abstract") or "",
                    url=url,
                    source="semantic_scholar",
                    year=paper.get("year"),
                )
            )
        return results

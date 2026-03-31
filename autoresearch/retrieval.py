from __future__ import annotations

from typing import List

import requests

from .config import Settings
from .messages import RetrieverOutput, Snippet


WIKIPEDIA_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
WIKIPEDIA_SEARCH_URL = "https://en.wikipedia.org/w/rest.php/v1/search/title"
DDG_URL = "https://api.duckduckgo.com/"


class WebRetriever:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _wikipedia_search(self, query: str) -> List[Snippet]:
        snippets: List[Snippet] = []
        response = requests.get(
            WIKIPEDIA_SEARCH_URL,
            params={"q": query, "limit": 3},
            timeout=self.settings.request_timeout_seconds,
            headers={"User-Agent": "AutoResearch/1.0"},
        )
        response.raise_for_status()
        data = response.json()

        for page in data.get("pages", []):
            title = page.get("title")
            if not title:
                continue
            summary_response = requests.get(
                WIKIPEDIA_SUMMARY_URL.format(title=title.replace(" ", "_")),
                timeout=self.settings.request_timeout_seconds,
                headers={"User-Agent": "AutoResearch/1.0"},
            )
            if summary_response.status_code != 200:
                continue
            summary_data = summary_response.json()
            extract = summary_data.get("extract")
            content_urls = summary_data.get("content_urls", {}).get("desktop", {})
            url = content_urls.get("page")
            if extract and url:
                snippets.append(Snippet(text=extract, url=url, title=summary_data.get("title", title)))
        return snippets

    def _duckduckgo_search(self, query: str) -> List[Snippet]:
        snippets: List[Snippet] = []
        response = requests.get(
            DDG_URL,
            params={"q": query, "format": "json", "no_redirect": 1, "no_html": 1, "skip_disambig": 1},
            timeout=self.settings.request_timeout_seconds,
            headers={"User-Agent": "AutoResearch/1.0"},
        )
        response.raise_for_status()
        data = response.json()

        abstract_text = data.get("AbstractText")
        abstract_url = data.get("AbstractURL")
        heading = data.get("Heading") or query
        if abstract_text and abstract_url:
            snippets.append(Snippet(text=abstract_text, url=abstract_url, title=heading))

        for topic in data.get("RelatedTopics", []):
            if isinstance(topic, dict) and topic.get("Text") and topic.get("FirstURL"):
                snippets.append(
                    Snippet(
                        text=topic["Text"],
                        url=topic["FirstURL"],
                        title=topic.get("Name") or heading,
                    )
                )
        return snippets[:3]

    def retrieve(self, keywords: List[str]) -> RetrieverOutput:
        query = " ".join(keywords)
        all_snippets: List[Snippet] = []

        for fetcher in (self._wikipedia_search, self._duckduckgo_search):
            try:
                all_snippets.extend(fetcher(query))
            except requests.RequestException:
                continue

        deduped = []
        seen = set()
        for snippet in all_snippets:
            key = (snippet.url, snippet.text[:120])
            if key in seen:
                continue
            seen.add(key)
            deduped.append(snippet)

        return RetrieverOutput(snippets=deduped[:8])

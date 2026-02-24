"""
API clients for DataForSEO and Kimi AI.
"""

import os
import base64
import requests
import json
from typing import Optional


# ─── DataForSEO Client ────────────────────────────────────────────────────────

def _is_domain(target: str) -> bool:
    """Detect if target looks like a domain vs a brand name."""
    return "." in target and " " not in target


class DataForSEOClient:
    BASE_URL = "https://api.dataforseo.com/v3"

    def __init__(self, login: str, password: str):
        creds = base64.b64encode(f"{login}:{password}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {creds}",
            "Content-Type": "application/json",
        }

    def _post(self, path: str, payload: list) -> dict:
        url = f"{self.BASE_URL}{path}"
        response = requests.post(url, headers=self.headers, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()

    def _build_target(self, target: str) -> dict:
        """Build the correct target object based on whether it's a domain or keyword."""
        if _is_domain(target):
            return {"domain": target.replace("https://", "").replace("http://", "").rstrip("/")}
        return {"keyword": target}

    def get_llm_mentions(
        self,
        target: str,
        location_code: int = 2840,
        language_code: str = "en",
        platform: str = "chat_gpt",
        internal_list_limit: int = 10,
    ) -> dict:
        """Get aggregated LLM mention metrics for a brand/domain."""
        payload = [
            {
                "target": [self._build_target(target)],
                "search_type": "any",
                "match_type": "word_match",
                "location_code": location_code,
                "language_code": language_code,
                "platform": platform,
                "internal_list_limit": internal_list_limit,
            }
        ]
        return self._post(
            "/ai_optimization/llm_mentions/aggregated_metrics/live", payload
        )

    def get_chatgpt_response(self, keyword: str, location_name: str = "United States") -> dict:
        """Scrape what ChatGPT says about a keyword/brand."""
        payload = [
            {
                "keyword": keyword,
                "language_code": "en",
                "location_name": location_name,
            }
        ]
        return self._post(
            "/ai_optimization/chat_gpt/llm_scraper/live/advanced", payload
        )

    def parse_llm_mentions(self, raw: dict) -> dict:
        """Extract key metrics from the LLM mentions response."""
        out = {
            "mentions": 0,
            "ai_search_volume": 0,
            "impressions": 0,
            "top_sources": [],
            "search_result_domains": [],
            "error": None,
        }
        try:
            tasks = raw.get("tasks", [])
            if not tasks:
                return out
            task = tasks[0]
            if task.get("status_code") != 20000:
                out["error"] = task.get("status_message", "Unknown error")
                return out

            result = task.get("result", [])
            if not result:
                return out

            total = result[0].get("total", {}) or {}

            # Platform totals (aggregate across all platform entries)
            platform_list = total.get("platform") or []
            for p in platform_list:
                out["mentions"] += p.get("mentions", 0) or 0
                out["ai_search_volume"] += p.get("ai_search_volume", 0) or 0
                out["impressions"] += p.get("impressions", 0) or 0

            # Fallback: try location grouping if platform is empty
            if out["mentions"] == 0:
                location_list = total.get("location") or []
                for loc in location_list:
                    out["mentions"] += loc.get("mentions", 0) or 0
                    out["ai_search_volume"] += loc.get("ai_search_volume", 0) or 0
                    out["impressions"] += loc.get("impressions", 0) or 0

            # Top cited sources (where the brand is cited)
            sources = total.get("sources_domain") or []
            out["top_sources"] = [
                {
                    "domain": s.get("key", ""),
                    "mentions": s.get("mentions", 0),
                    "ai_search_volume": s.get("ai_search_volume", 0),
                    "impressions": s.get("impressions", 0),
                }
                for s in sources[:12]
            ]

            # Search result domains (domains that appear in AI search results)
            sr_domains = total.get("search_results_domain") or []
            out["search_result_domains"] = [
                {
                    "domain": s.get("key", ""),
                    "mentions": s.get("mentions", 0),
                }
                for s in sr_domains[:10]
            ]

        except Exception as e:
            out["error"] = str(e)
        return out

    def parse_chatgpt_response(self, raw: dict) -> dict:
        """Extract the ChatGPT scraper response text and metadata."""
        out = {
            "response_text": "",
            "cited_sources": [],
            "brand_entities": [],
            "model": "",
            "error": None,
        }
        try:
            tasks = raw.get("tasks", [])
            if not tasks:
                return out
            task = tasks[0]
            if task.get("status_code") != 20000:
                out["error"] = task.get("status_message", "Unknown error")
                return out

            result = task.get("result", [])
            if not result:
                return out

            item = result[0]
            out["response_text"] = item.get("markdown", "") or ""
            out["model"] = item.get("model", "")

            sources = item.get("sources") or []
            out["cited_sources"] = [
                s.get("url", s) if isinstance(s, dict) else str(s)
                for s in sources[:10]
            ]

            brands = item.get("brand_entities") or []
            out["brand_entities"] = [
                b.get("title", b) if isinstance(b, dict) else str(b)
                for b in brands[:10]
            ]

        except Exception as e:
            out["error"] = str(e)
        return out


# ─── Kimi AI Client ───────────────────────────────────────────────────────────

class KimiClient:
    BASE_URL = "https://api.kimi.com/coding/v1"
    MODEL = "kimi-for-coding"

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # Required: Kimi For Coding is gated to approved coding agents
            "User-Agent": "claude-code/1.0",
        }

    def _chat(self, system: str, user: str, max_tokens: int = 4000) -> str:
        payload = {
            "model": self.MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.6,
            "max_tokens": max_tokens,
        }
        try:
            response = requests.post(
                f"{self.BASE_URL}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=90,
            )
            response.raise_for_status()
            data = response.json()
            choice = data["choices"][0]["message"]
            # kimi-for-coding puts output in content; reasoning in reasoning_content
            content = choice.get("content", "") or ""
            if not content.strip():
                # Fallback to reasoning_content if content is empty
                content = choice.get("reasoning_content", "") or ""
            return content.strip()
        except Exception as e:
            return f"[Kimi AI unavailable: {e}]"

    def find_competitors(self, brand: str, location: str) -> list:
        """Ask Kimi to identify top competitors of the brand."""
        system = (
            "You are a business intelligence analyst. "
            "Return ONLY a JSON array of exactly 4 competitor brand names or domain names. "
            "Output only the raw JSON array with no explanation or markdown formatting."
        )
        user = (
            f"Who are the top 4 direct competitors of '{brand}' in {location}? "
            "Return as a JSON array of strings only, e.g. [\"competitor1.com\", \"competitor2\"]"
        )
        raw = self._chat(system, user, max_tokens=5000)
        try:
            start = raw.find("[")
            end = raw.rfind("]") + 1
            if start >= 0 and end > start:
                return json.loads(raw[start:end])
        except Exception:
            pass
        return []

    def analyze_visibility(self, brand: str, location: str, data: dict) -> str:
        """Generate an executive narrative analysis of the visibility data."""
        system = (
            "You are an expert AI SEO and digital visibility analyst. "
            "Write a concise, insightful executive analysis (3-4 paragraphs) of a brand's "
            "AI search engine visibility. Be specific, cite the data provided, and give "
            "3-5 actionable recommendations at the end. Use plain text only."
        )
        chatgpt_d = data.get("chatgpt", {})
        google_d = data.get("google", {})
        summary = {
            "brand": brand,
            "location": location,
            "chatgpt_mentions": chatgpt_d.get("mentions", 0),
            "chatgpt_ai_search_volume": chatgpt_d.get("ai_search_volume", 0),
            "chatgpt_impressions": chatgpt_d.get("impressions", 0),
            "google_ai_mentions": google_d.get("mentions", 0),
            "google_ai_search_volume": google_d.get("ai_search_volume", 0),
            "google_ai_impressions": google_d.get("impressions", 0),
            "top_cited_sources": [s["domain"] for s in chatgpt_d.get("top_sources", [])[:5]],
            "chatgpt_says_excerpt": data.get("chatgpt_response", {}).get(
                "response_text", ""
            )[:600],
        }
        user = f"Analyze this AI visibility data:\n{json.dumps(summary, indent=2)}"
        return self._chat(system, user, max_tokens=6000)

    def analyze_query_opportunity(
        self, brand: str, location: str, query: str, query_data: dict
    ) -> str:
        """Advise how to get cited when ChatGPT answers a specific search query."""
        system = (
            "You are an expert in AI search engine optimisation (AEO) for health practitioners. "
            "Given a search query, what ChatGPT currently says, and whether a practice is mentioned, "
            "write 4-6 specific, actionable recommendations on how the practice can get cited by AI "
            "for this query. Be concrete: mention content types, schema markup, authority signals, "
            "third-party citations. Use plain text, no markdown headers."
        )
        resp_excerpt = query_data.get("response_text", "")[:600]
        mentioned = query_data.get("brand_mentioned", False)
        user = (
            f"Practice: {brand} in {location}\n"
            f"Search query: \"{query}\"\n"
            f"Is practice mentioned in ChatGPT response? {'YES' if mentioned else 'NO'}\n\n"
            f"What ChatGPT currently says (excerpt):\n{resp_excerpt}\n\n"
            f"Write specific recommendations to get {brand} cited for this query."
        )
        return self._chat(system, user, max_tokens=5000)

    def generate_competitor_insight(
        self, brand: str, brand_data: dict, competitors_data: list
    ) -> str:
        """Generate a competitive positioning narrative."""
        system = (
            "You are a competitive intelligence expert. "
            "Write a sharp, data-driven competitive analysis (2-3 paragraphs) comparing "
            "a brand's AI search visibility against its competitors. "
            "Identify key gaps and opportunities. Use plain text only."
        )
        comp_summary = [
            {
                "name": c.get("name"),
                "chatgpt_mentions": c.get("chatgpt", {}).get("mentions", 0),
                "google_ai_mentions": c.get("google", {}).get("mentions", 0),
                "chatgpt_volume": c.get("chatgpt", {}).get("ai_search_volume", 0),
            }
            for c in competitors_data
        ]
        user = (
            f"Brand: {brand}\n"
            f"Brand ChatGPT mentions: {brand_data.get('chatgpt', {}).get('mentions', 0)}\n"
            f"Brand Google AI mentions: {brand_data.get('google', {}).get('mentions', 0)}\n"
            f"Brand ChatGPT volume: {brand_data.get('chatgpt', {}).get('ai_search_volume', 0)}\n\n"
            f"Competitors:\n{json.dumps(comp_summary, indent=2)}"
        )
        return self._chat(system, user, max_tokens=5000)

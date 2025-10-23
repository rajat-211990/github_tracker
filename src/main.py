"""
src/main.py
------------
GitHub Activity Tracker
-----------------------
Fetches a user's recent public GitHub activity using the REST API,
groups events by repository, and reports their top 3 event types
per repository.

Features:
- Handles pagination (up to 300 events per GitHub API rules)
- Works without authentication (optional token supported)
- Prints ETag / rate-limit headers for transparency
- Clean separation of fetch → process → display
"""

import os
import requests
from collections import defaultdict, Counter
from typing import Tuple, List, Union

API_TEMPLATE = "https://api.github.com/users/{username}/events/public"
DEFAULT_PER_PAGE = 100
MAX_EVENTS = 300


# -------------------------------------------------------------------
# Network layer
# -------------------------------------------------------------------
def fetch_user_events_paginated(username: str, etag: str = None) -> Tuple[int, dict, Union[List[dict], str]]:
    """
    Fetch recent public events for a user with pagination and optional ETag.

    Returns:
        (status_code, metadata, payload)
        - status_code: HTTP status (200, 304, etc.)
        - metadata: selected headers (ETag, rate limits)
        - payload: list of event dicts (if 200) or string error
    """
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-activity-tracker/1.0",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    if etag:
        headers["If-None-Match"] = etag

    all_events = []
    page = 1

    while True:
        params = {"per_page": DEFAULT_PER_PAGE, "page": page}
        url = API_TEMPLATE.format(username=username)
        resp = requests.get(url, headers=headers, params=params, timeout=15)

        meta = {
            "ETag": resp.headers.get("ETag"),
            "X-Poll-Interval": resp.headers.get("X-Poll-Interval"),
            "X-RateLimit-Limit": resp.headers.get("X-RateLimit-Limit"),
            "X-RateLimit-Remaining": resp.headers.get("X-RateLimit-Remaining"),
            "X-RateLimit-Reset": resp.headers.get("X-RateLimit-Reset"),
        }

        # 304 = no new events
        if resp.status_code == 304:
            return 304, meta, "Not Modified (use cached data)"

        if resp.status_code != 200:
            return resp.status_code, meta, resp.text

        page_events = resp.json() or []
        if not isinstance(page_events, list):
            return resp.status_code, meta, "Unexpected response shape"

        all_events.extend(page_events)

        if len(page_events) < DEFAULT_PER_PAGE or len(all_events) >= MAX_EVENTS:
            all_events = all_events[:MAX_EVENTS]
            break

        page += 1

    return 200, meta, all_events


# -------------------------------------------------------------------
# Processing logic
# -------------------------------------------------------------------
def group_events_by_repo(events: List[dict]) -> dict:
    grouped = defaultdict(list)
    for event in events:
        repo_name = event.get("repo", {}).get("name")
        if repo_name:
            grouped[repo_name].append(event)
    return grouped


def get_top_event_types(repo_events: List[dict]) -> List[str]:
    event_types = [e.get("type") for e in repo_events if e.get("type")]
    return [etype for etype, _ in Counter(event_types).most_common(3)]


def analyze_user_activity(username: str, etag: str = None) -> dict:
    """
    Core analysis function — fetch + compute per-repo stats.
    """
    status, meta, payload = fetch_user_events_paginated(username, etag)

    if status != 200:
        return {"status": status, "meta": meta, "message": payload}

    if len(payload) == 0:
        return {"status": 200, "meta": meta, "events_count": 0, "summary": {}}

    grouped = group_events_by_repo(payload)
    summary = {}

    for repo_name, repo_events in grouped.items():
        is_owned = repo_name.startswith(f"{username}/")
        top_events = get_top_event_types(repo_events)
        summary[repo_name] = {
            "owned_by_user": is_owned,
            "top_event_types": top_events,
            "event_count": len(repo_events),
        }

    return {
        "status": 200,
        "meta": meta,
        "events_count": len(payload),
        "summary": summary,
    }


# -------------------------------------------------------------------
# CLI / Entry point
# -------------------------------------------------------------------
def print_summary(username: str, result: dict):
    """
    Pretty-print the analysis report to console.
    """
    print("\n--- GitHub Activity Summary ---\n")
    print(f"User: {username}")
    print(f"HTTP Status: {result['status']}")
    meta = result.get("meta", {})
    if meta.get("ETag"):
        print(f"ETag: {meta['ETag']}")
    if meta.get("X-RateLimit-Remaining"):
        print(f"Rate-Limit Remaining: {meta['X-RateLimit-Remaining']}\n")

    if result["status"] != 200:
        print(f"⚠️  Error / Message: {result.get('message')}")
        return

    if result.get("events_count", 0) == 0:
        print("No recent public events found (last 30 days).")
        return

    for repo, data in result["summary"].items():
        print(f"📦 {repo}")
        print(f"   Owned by user: {'✅' if data['owned_by_user'] else '❌'}")
        print(f"   Events in this repo: {data['event_count']}")
        print(f"   Top event types: {', '.join(data['top_event_types'])}\n")


def main():
    username = input("Enter GitHub username: ").strip()
    print("\nFetching activity...")
    try:
        result = analyze_user_activity(username)
        print_summary(username, result)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()

from urllib.parse import quote

from .http import get_json


def wikipedia(query):
    # Prottyush, the API returns a dictionary, so I read the fields I need from it.
    data = get_json("https://en.wikipedia.org/w/api.php", {
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrlimit": 1, "prop": "extracts", "exintro": 1, "explaintext": 1,
        "redirects": 1, "format": "json", "formatversion": 2})
    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return "No Wikipedia article found."
    page = pages[0]
    title = page["title"]
    url = "https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_"))
    return f"{title}\n{page.get('extract', 'No summary available.')[:1800]}\n{url}"


def wikidata(query):
    # Prottyush, the API returns a dictionary, so I read the fields I need from it.
    data = get_json("https://www.wikidata.org/w/api.php", {
        "action": "wbsearchentities", "search": query, "language": "en",
        "limit": 3, "format": "json"})
    items = data.get("search", [])
    if not items:
        return "No Wikidata entities found."
    return "\n".join(f"{item.get('label', item['id'])} ({item['id']}) — "
                     f"{item.get('description', 'No description')}\n"
                     f"https://www.wikidata.org/wiki/{item['id']}" for item in items)

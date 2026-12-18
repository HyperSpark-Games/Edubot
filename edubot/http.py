import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def get_json(base, params):
    # The user-agent identifies our app when it asks a website for JSON.
    request = Request(base + "?" + urlencode(params), headers={
        "User-Agent": "EduBotDesktop/1.0 (educational desktop application)",
        "Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        data = json.load(response)
    if "error" in data:
        raise ValueError("The online service returned an error.")
    return data

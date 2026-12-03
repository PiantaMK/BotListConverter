import json
import requests

from utils.format import SteamID

TIMEOUT = 30

def get_latest_archived_url(url):
    try:
        data = requests.get(
            "http://archive.org/wayback/available",
            params={"url": url},
            timeout=TIMEOUT,
        ).json()
    except (requests.RequestException, ValueError):
        return None
    closest = data.get('archived_snapshots', {}).get('closest')
    if closest and closest.get('available', True):
        return closest.get('url')
    return None

def _try_get(url):
    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as e:
        print(f"Request to {url} failed: {e}")
        return None
    if response.status_code == 200:
        return str(response.text)
    print(f"Request to {url} returned HTTP {response.status_code}")
    return None

def getlist(url):
    text = _try_get(url)
    if text is not None:
        return text

    archived = get_latest_archived_url(url)
    if archived:
        print(f"Falling back to archived copy: {archived}")
        text = _try_get(archived)
        if text is not None:
            return text

    raise RuntimeError(f"Could not download {url} (no working archive.org snapshot either).")

def parse_generic(lst):
    return [SteamID(i).id64 for i in lst.splitlines() if i.strip()]

def parse_tf2bd(lst):
    return [SteamID(p['steamid']).id64 for p in json.loads(lst)['players']]

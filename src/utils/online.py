import io
import json
import re
import zipfile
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

def _raw_archive_url(archived):
    # "id_" makes the Wayback Machine serve the original bytes (no toolbar / rewriting)
    return re.sub(r"(/web/\d+)/", r"\1id_/", archived, count=1)

def _try_get(url, binary=False):
    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as e:
        print(f"Request to {url} failed: {e}")
        return None
    if response.status_code == 200:
        return response.content if binary else str(response.text)
    print(f"Request to {url} returned HTTP {response.status_code}")
    return None

def _fetch(url, binary=False, validate=lambda data: True):
    data = _try_get(url, binary)
    if data is not None and validate(data):
        return data

    archived = get_latest_archived_url(url)
    if archived:
        archived = _raw_archive_url(archived)
        print(f"Falling back to archived copy: {archived}")
        data = _try_get(archived, binary)
        if data is not None and validate(data):
            return data

    raise RuntimeError(f"Could not download {url} (no working archive.org snapshot either).")

def getlist(url):
    return _fetch(url)

def getzip(url):
    """Download a .zip and return {filename: text} for every file inside it."""
    data = _fetch(url, binary=True, validate=lambda b: zipfile.is_zipfile(io.BytesIO(b)))
    files = {}
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if not info.is_dir():
                files[info.filename] = zf.read(info).decode("utf-8", errors="ignore")
    return files

def parse_generic(lst):
    return [SteamID(i).id64 for i in lst.splitlines() if i.strip()]

def parse_tf2bd(lst):
    return [SteamID(p['steamid']).id64 for p in json.loads(lst)['players']]

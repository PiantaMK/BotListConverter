import io
import json
import os
import re
import zipfile
from urllib.parse import urlparse

import requests

try:
    # impersonates a real browser's TLS/HTTP2 fingerprint, which Cloudflare checks
    from curl_cffi import requests as cffi_requests
except ImportError:
    cffi_requests = None

from utils.format import SteamID

TIMEOUT = 30
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CLOUDFLARE_FILE = os.path.join(ROOT_DIR, 'cloudflare.json')

def _cloudflare_settings(url):
    """Per-host cf_clearance cookie + User-Agent copied from your browser (see README)."""
    try:
        with open(CLOUDFLARE_FILE, 'r') as f:
            settings = json.load(f)
    except (OSError, ValueError):
        return {}
    host = urlparse(url).hostname or ''
    for key, value in settings.items():
        if not key.startswith('_') and (host == key or host.endswith('.' + key)):
            return value if isinstance(value, dict) else {}
    return {}

def _is_cloudflare_challenge(response):
    if response.headers.get('cf-mitigated') == 'challenge':
        return True
    return response.status_code in (403, 503) and b'Just a moment' in response.content[:4096]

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

def _request(url):
    if cffi_requests is None:
        return requests.get(url, timeout=TIMEOUT)

    cf = _cloudflare_settings(url)
    headers, cookies = {}, {}
    if cf.get('user_agent'):
        headers['User-Agent'] = cf['user_agent']
    if cf.get('cf_clearance'):
        cookies['cf_clearance'] = cf['cf_clearance']
    return cffi_requests.get(url, impersonate='chrome', headers=headers,
                             cookies=cookies, timeout=TIMEOUT)

def _try_get(url, binary=False):
    try:
        response = _request(url)
    except Exception as e:  # requests and curl_cffi raise different exception types
        print(f"Request to {url} failed: {e}")
        return None
    if response.status_code == 200:
        return response.content if binary else str(response.text)
    if _is_cloudflare_challenge(response):
        if cffi_requests is None:
            print(f"{url} is behind a Cloudflare challenge. Install curl_cffi (pip install curl_cffi) and see the README.")
        elif _cloudflare_settings(url).get('cf_clearance'):
            print(f"{url} is behind a Cloudflare challenge and the cf_clearance cookie in cloudflare.json was rejected (expired, or a different IP/User-Agent).")
        else:
            print(f"{url} is behind a Cloudflare challenge. You can add a cf_clearance cookie to cloudflare.json (see README).")
    else:
        print(f"Request to {url} returned HTTP {response.status_code}")
    return None

def _fetch(url, binary=False, validate=lambda data: True, local_fallback=None):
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

    if local_fallback:
        path = os.path.join(ROOT_DIR, local_fallback)
        if os.path.isfile(path):
            print(f"Falling back to bundled copy: {local_fallback} (may be outdated)")
            with open(path, 'rb') as f:
                data = f.read()
            data = data if binary else data.decode('utf-8', errors='ignore')
            if validate(data):
                return data

    raise RuntimeError(f"Could not download {url} (no working archive.org snapshot or bundled copy either).")

def getlist(url):
    return _fetch(url)

def getzip(url, local_fallback=None):
    """Download a .zip and return {filename: text} for every file inside it."""
    data = _fetch(url, binary=True, validate=lambda b: zipfile.is_zipfile(io.BytesIO(b)),
                  local_fallback=local_fallback)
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

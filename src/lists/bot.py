import json

from utils.online import getzip
from utils.format import SteamID

# Rijin's detection list. The zip holds a single JSON file shaped like:
# {"[U:1:123]": {"seen_on_tf2": true, "seen_on_l4d2": false,
#                "detection_count": 3, "detections": [{"server", "detection", "time"}, ...]}}
GET = "https://tritiumproject.net/trollers/rejin2026.zip"
# used when the site (Cloudflare) and archive.org both fail; refresh it now and then
BUNDLED = "data/rejin2026.zip"

_pretty = "Rijin - Bot"
def _main():
    ids = []
    for name, text in getzip(GET, BUNDLED).items():
        if not name.lower().endswith(".json"):
            continue
        for steamid, info in json.loads(text).items():
            if info.get("seen_on_tf2", True):  # skip L4D2-only entries
                ids.append(SteamID(steamid).id64)
    if not ids:
        raise RuntimeError(f"No TF2 entries found in {GET}")
    return ids

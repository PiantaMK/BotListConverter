# BotListConverter 
Script that converts BotLists into a valid playerlist of a chosen format.

---

# List of supported formats:
- Nullcore (`ncc`)
- Lmaobox
  - Config (`lbox_cfg`)
  - Lua (`lbox_lua`)
- Amalgam (`amalgam`)
- *hook (`cathook`)
- TF2BD **(WIP, untested)** (`tf2bd`)

# List of supported databases:
- d3fc0n6's:
    - Cheater list (`cheater`)
    - Tacobot list (`tacobot`)
    - Pazer list (`pazer`)
- Rijin's bot list (`bot`)
- megascatterbomb's Mega Cheater Database (`mcdb`)
- Groups of your own choice (`steam`) (More details below.)
- Sleepy List RGL bans (`sleepy-rgl`)
- Sleepy List bot list (`sleepy-bot`)
- Your own ID lists (any `.py` file you add to `src/lists`, details below)

# How to use:
1. Make sure python is installed. You can get it at https://www.python.org/downloads/. Make sure you add it to the PATH too, or else it'll be more difficult to use.
2. Download the source and open a command prompt or powershell window where you opened it. This can be done in the File Explorer by pressing `File -> Open Windows Powershell` or clicking the directory bar, typing `cmd` and pressing Enter.
3. Install the requirements. `python -m pip install -r requirements.txt`
3. Run the script in the prompt you just opened. ```python .\main.py --help``` will display information on how to use it.
4. Once you finish using it, import the newly exported playerlist into whatever training software you're using.

---
# Launch options
Parameter | Description
--------- | -----------
`-l` | The list to download.
`-f` | The output format.
`-m` | Merge all steam group lists into one.

## Example usage:
### To export a bot list for Nullcore:
```powershell
python .\main.py -l bot -f ncc
```
### To export a list of TF2BD users for Amalgam:
```powershell
python .\main.py -l pazer -f amalgam
```
---
# Cloudflare-protected lists (`bot`)
Rijin's list is hosted behind a Cloudflare "Just a moment..." check. The script tries, in order:
1. A direct download using `curl_cffi` (looks like Chrome to Cloudflare; this alone sometimes works on a home connection).
2. The same download with a `cf_clearance` cookie from your own browser, if you set one up (below).
3. The latest archive.org copy, if one exists.
4. The copy bundled in `data/rejin2026.zip`, which may be outdated.

To set up the cookie:
1. Open https://tritiumproject.net/trollers/rejin2026.zip in your normal browser and let the check finish. The download starting means it worked.
2. Press F12 -> Application (Chrome/Edge) or Storage (Firefox) -> Cookies -> `tritiumproject.net`, and copy the value of `cf_clearance`.
3. Copy your browser's User-Agent. In the F12 console, run `navigator.userAgent`.
4. Copy `cloudflare_example.json` to `cloudflare.json` and paste both values in.

The cookie only works from the same internet connection and with the same User-Agent, and it expires after a while. When the script says it was rejected, repeat the steps. `cloudflare.json` is gitignored, so it won't get committed.

---
# Groups layout explanation
<details>
  <summary>How to get the guild IDs</summary>

  ![showcase](https://i.postimg.cc/gkfXrP9c/image.png)
  
</details>

This is the layout of the group file (e.g. groups.txt)
```
somegroupid
whatevergroup
COWHOOKLOVERS
```

---
# Credits
- [Leadscales](https://github.com/leadscales) - for making the [original version](https://github.com/leadscales/PazerListNCC)
- [Surepy/sleepy](https://github.com/surepy) - for the [base](https://github.com/surepy/tf2db-sleepy-list/blob/main/export_megacheaterdb_as_tf2bd.py) for the [MCDB parser](https://github.com/PiantaMK/BotListConverter/blob/main/src/lists/mcdb.py)

# Custom ID lists
Create a python file in the `src/lists` directory.  
Requires:
- A value named `_name`. (your own name of the list.)  
- A function named `_main` that returns a dict or list of SteamIDs.
- You might want to import the `SteamID` class from `src.utils.format` to make it easier to work with SteamIDs.
<details>
  <summary>Very simple example</summary>

  ```python
  _name = 'My own list'

  def _main():
    id1 = SteamID('STEAM_0:0:12345678').id64
    id2 = SteamID('STEAM_0:0:87654321').id64
    return [id1, id2]
  ```
  A more detailed example can be found in `src/lists/_example.py`.
</details>

# Community server banlists
- Scripts that generate a list of SteamIDs from a community server banlist are found in `src/gen`.

- They generate a JSON list of SteamIDs that can be used in the converter.

- **WARNING: I am not responsible for IP blocks from website admins.**

- Supported websites:

    - SourceBans
    - SourceBans++
    - [Rent-a-Medic](https://rentamedic.org/)

(`src/lists/_example.py` is an example of converting this format into a list of IDs.)
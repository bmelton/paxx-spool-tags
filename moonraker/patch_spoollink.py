"""Quick test patch for Paxx's spoollink.py: also read card_uids as the JSON list LayerLab's Spool
Tags plugin (and Bespok3d's Spoolman Bridge) write, not only Paxx's comma-separated hex.
Usage: python3 -I patch_spoollink.py <spoollink.py>   (edits in place; safe to run twice)"""
import sys

OLD = '''def _parse_card_uids(spool: dict) -> List[str]:
    raw = _unquote((spool.get("extra") or {}).get("card_uids") or "")
'''
NEW = '''def _parse_card_uids(spool: dict) -> List[str]:
    value = (spool.get("extra") or {}).get("card_uids") or ""
    # paxx-spool-tags: Spool Tags / Bespok3d's Spoolman Bridge store a JSON list in the string
    try:
        uids = json.loads(json.loads(value))
        if isinstance(uids, list):
            return [str(u).strip().upper() for u in uids if str(u).strip()]
    except (ValueError, TypeError):
        pass
    raw = _unquote(value)
'''


def patch(text):
    if "paxx-spool-tags:" in text:
        return text
    if text.count(OLD) != 1:
        raise SystemExit("spoollink.py doesn't look like the version this patch was made for - not patched")
    return text.replace(OLD, NEW)


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path) as f:
        text = f.read()
    with open(path, "w") as f:
        f.write(patch(text))
    print("patched" if "paxx-spool-tags:" not in text else "already patched")

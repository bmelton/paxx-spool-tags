"""The patched _parse_card_uids reads both formats: Paxx's own (comma-separated hex in a JSON
string) and LayerLab's Spool Tags plugin's (a JSON list in a JSON string). Unpatched, only Paxx's.
Run: python3 -I tests/test_spoollink_patch.py"""
import json
import pathlib
import runpy

ROOT = pathlib.Path(__file__).resolve().parent.parent
patch = runpy.run_path(str(ROOT / "moonraker/patch_spoollink.py"))["patch"]


def parser(text):
    """_unquote and _parse_card_uids from a spoollink.py, without Moonraker."""
    start = text.index("def _unquote(")
    end = text.index("def _parse_tag_uids(")
    ns = {"json": json, "List": list}
    exec(text[start:end], ns)
    return ns["_parse_card_uids"]


stock = (ROOT / "tests/paxx/spoollink.py").read_text()
patched = patch(stock)
assert patch(patched) == patched                                    # safe to run twice

uids = ["04a1b2c3d4e5f6", "04ffeeddccbbaa"]
plugin_form = json.dumps(json.dumps(uids))               # Spool Tags' card_uids_extra()
paxx_form = json.dumps(",".join(u.upper() for u in uids))  # Paxx's _spoolman_patch_card_uids()
want = [u.upper() for u in uids]

assert parser(stock)({"extra": {"card_uids": plugin_form}}) != want  # the bug
for form in (plugin_form, paxx_form):
    assert parser(patched)({"extra": {"card_uids": form}}) == want, form
assert parser(patched)({"extra": {}}) == []
assert parser(patched)({"extra": {"card_uids": json.dumps("12345678")}}) == ["12345678"]
print("ok")

"""End to end on an emulated NTAG215: LayerLab's spool_tags_writer.py, unchanged, writes, looks
and clears through paxx_ntag_hooks on a fake of Paxx's reader, and Paxx's own NDEF parser reads
the result. Run: python3 -I tests/test_paxx.py"""
import importlib
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent

# --- a fake of Paxx's patched fm175xx_reader: same names, an NTAG215 in memory ----------------
FAKE_READER = '''
FM175XX_OK = 0
FM175XX_CARD_COMM_ERR = -22
FM175XX_CARD_TIMER_ERR = -23
FM175XX_SET, FM175XX_RESET = 1, 0
FM175XX_CMD_TRANSCEIVE = 0x0C
FM175XX_MIFARE_CARD_TYPE_NTAG = 0x00
FM175XX_NTAG215_TOTAL_SIZE = 540

class Fm175xxCmdMetaData: pass

class Fm175xxReturnVal:
    def __init__(self):
        self.err_code = None
        self.out_param = None

class Picc:
    def __init__(self):
        self.UID = [0x88, 0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6, 0, 0, 0, 0]   # cascade buffer

class FM175XXReader:
    def __init__(self):
        uid = [0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6]
        self.tag = [[uid[0], uid[1], uid[2], 0x88 ^ uid[0] ^ uid[1] ^ uid[2]], uid[3:7], [0] * 4,
                    [0xE1, 0x10, 0x3E, 0x00], [0x03, 0x00, 0xFE, 0x00]] + [[0] * 4 for _ in range(130)]
        self.enabled = True
        self.budget = None          # RF exchanges left before the tag turns out of range
        self._first_scan_fail_fast = False
        self.__picc_a = Picc()
        self.__card_info_read_flag = 0
        self.__card_info_deal_cb = None

    def _rf(self):
        if self.budget is None:
            return True
        self.budget -= 1
        return self.budget >= 0

    def register_cb_2_card_info_deal(self, cb):
        self.__card_info_deal_cb = cb

    def request_read_card_info(self, ch):
        self.__card_info_read_flag |= 1 << ch

    def __reader_a_ntag_page_read(self, page):
        r = Fm175xxReturnVal()
        if not self._rf() or page >= len(self.tag):
            r.err_code = FM175XX_CARD_COMM_ERR
            return r
        r.err_code = FM175XX_OK
        r.out_param = sum((list(self.tag[(page + i) % len(self.tag)]) for i in range(4)), [])
        return r

    def __command_exe(self, cmd):
        r = Fm175xxReturnVal()
        cmd.bytes_recved = 0
        b = cmd.send_buff
        if self._rf() and b[0] == 0xA2 and 4 <= b[1] <= 129 and cmd.send_crc_en == FM175XX_SET:
            self.tag[b[1]] = list(b[2:6])
            r.err_code = FM175XX_CARD_COMM_ERR      # the 4-bit ACK reads as an error on this chip
        else:
            r.err_code = FM175XX_CARD_TIMER_ERR
        r.out_param = cmd
        return r

    def __reader_a_activate(self):
        return FM175XX_OK

    def __reader_a_ntag215_read_all_data(self, retry_times=3):
        r = Fm175xxReturnVal()
        r.err_code, r.out_param = FM175XX_OK, sum(self.tag, [])
        return r
'''


def load():
    pkg = pathlib.Path(tempfile.mkdtemp()) / "extras"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "fm175xx_reader.py").write_text(FAKE_READER)
    for f in ("paxx_ntag_hooks.py", "spool_tags_writer.py"):
        (pkg / f).write_text((ROOT / "klipper/extras" / f).read_text())
    for f in ("filament_protocol.py", "filament_protocol_ndef.py"):
        (pkg / f).write_text((ROOT / "tests/paxx" / f).read_text())
    for name in ("cryptography", "cryptography.hazmat", "cryptography.hazmat.primitives",
                 "cryptography.hazmat.primitives.asymmetric", "cryptography.hazmat.backends",
                 "cryptography.exceptions"):      # only the signed-tag path needs it
        m = sys.modules[name] = types.ModuleType(name)
        m.__getattr__ = lambda attr: type(attr, (Exception,), {})
    sys.path.insert(0, str(pkg.parent))
    return [importlib.import_module("extras." + n) for n in
            ("fm175xx_reader", "paxx_ntag_hooks", "spool_tags_writer", "filament_protocol_ndef")]


class Reactor:
    NEVER, NOW = 9e99, 0

    def monotonic(self):
        return 100.0

    def register_timer(self, cb, when):
        return cb

    def update_timer(self, t, when):
        pass

    def register_async_callback(self, cb):
        cb()


class Printer:
    command_error = RuntimeError

    def __init__(self, objs):
        self.objs, self.events, self.reactor = objs, {}, Reactor()
        self.objs["gcode"] = types.SimpleNamespace(register_command=lambda *a, **k: None)

    def lookup_object(self, name, default=None):
        return self.objs.get(name, default)

    def register_event_handler(self, ev, cb):
        self.events.setdefault(ev, []).append(cb)

    def get_reactor(self):
        return self.reactor

    def fire(self, ev):
        for cb in self.events.get(ev, []):
            cb()


def main():
    fmm, hooks, stw, ndef = load()
    fm = fmm.FM175XXReader()
    printer = Printer({"fm175xx_reader": fm})
    config = types.SimpleNamespace(get_printer=lambda: printer)
    shim = hooks.load_config(config)
    w = stw.load_config(config)
    printer.fire("klippy:connect")
    printer.fire("klippy:ready")
    assert shim.get_status()["hooked"], shim.get_status()
    read_all = lambda: fm._FM175XXReader__reader_a_ntag215_read_all_data(3)

    # normal read, nothing armed: Paxx's own read comes through untouched
    r = read_all()
    assert r.err_code == 0 and len(r.out_param) == 540 and r.out_param[16:19] == [3, 0, 0xFE]

    # write, with the tag leaving part way through the first pass
    data = stw.spool_json("Sunlu", "PLA", "Silk", "D4AF37", weight=1000, td=4.2)
    w.armed[0] = job = stw.new_arm(stw.ndef_bytes(data), data)
    fm._FM175XXReader__card_info_read_flag = 1            # the reader is scanning head 1 only
    fm.budget = 8
    read_all()
    assert job["state"] == "writing" and fm.tag[4] == stw.BLANK4, job["message"]   # half-written = blank
    fm.budget = None
    r = read_all()
    assert job["state"] == "done", job["message"]
    err, info = ndef.ndef_proto_data_parse(r.out_param)                # Paxx parses the fresh read
    assert err == 0 and info["VENDOR"] == "Sunlu" and info["MAIN_TYPE"] == "PLA", (err, info)
    assert info["SUB_TYPE"] == "Silk" and info["CARD_UID"] == [4, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6]

    # look: the writer sees the spool, Paxx gets a blank, and the deal callback is held back
    passed = []
    fm.register_cb_2_card_info_deal(lambda *a: passed.append(a))
    assert w._guard(fm)
    w.peek[0] = {"at": 100.0, "answered": False}
    r = read_all()
    assert w.looked[0]["spool"]["type"] == "PLA" and w.looked[0]["spool"]["td"] == 4.2 and w.looked[0]["uid"] == "04A1B2C3D4E5F6"
    assert r.out_param == [0] * 540
    fm._FM175XXReader__card_info_deal_cb(0, 0, 0, 0, r.out_param)
    assert passed == [], "a look reached the printer"

    # clear
    w.armed[0] = clr = stw.new_clear()
    read_all()
    assert clr["state"] == "done", clr["message"]
    assert fm.tag[4] == stw.BLANK4 and all(p == [0] * 4 for p in fm.tag[5:5 + len(clr["pages"]) - 1])
    print("ok")


if __name__ == "__main__":
    main()

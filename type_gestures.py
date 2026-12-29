"""Types your VR hand gestures into whatever window you have open, such as Notepad.

1. Run this file. Windows: double-click it. Mac: in Terminal, python3 ~/Downloads/type_gestures.py
2. Click into Notepad, TextEdit, Notes or any other program.
3. Make a gesture in the headset. Close this window to stop.

It needs Python 3.8 or newer and nothing else. It can only ever type the words listed below.
"""
import json, os, socket, ssl, struct, subprocess, sys, threading, time

CODE = "ABCDEF"          # the 6 letters shown on the Hand Skeleton page
NEW_LINE = True          # press Enter after each gesture

WORDS = {                # change the right side to anything you like
    "thumbs-up": "Thumbs up",
    "thumbs-down": "Thumbs down",
    "peace": "Peace sign",
    "point": "Pointing",
    "fist": "Fist",
    "open-hand": "Open hand",
    "ok": "OK sign",
    "rock-on": "Rock on",
    "call-me": "Call me",
}

RELAYS = [("broker.emqx.io", 8883, True), ("broker.hivemq.com", 8883, True)]
if os.environ.get("HS_TEST_RELAY"):
    RELAYS = [("127.0.0.1", int(os.environ["HS_TEST_RELAY"]), False)]


# ---- typing -------------------------------------------------------------
def type_windows(text):
    import ctypes
    U = ctypes.c_size_t

    class KEY(ctypes.Structure):
        _fields_ = [("vk", ctypes.c_uint16), ("scan", ctypes.c_uint16), ("flags", ctypes.c_uint32), ("time", ctypes.c_uint32), ("extra", U)]

    class MOUSE(ctypes.Structure):   # only here so the structure has the size Windows expects
        _fields_ = [("dx", ctypes.c_int32), ("dy", ctypes.c_int32), ("data", ctypes.c_uint32), ("flags", ctypes.c_uint32), ("time", ctypes.c_uint32), ("extra", U)]

    class BOTH(ctypes.Union):
        _fields_ = [("key", KEY), ("mouse", MOUSE)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", ctypes.c_uint32), ("u", BOTH)]

    events = []
    for ch in text:
        if ch == "\n":
            events += [(0x0D, 0, 0), (0x0D, 0, 2)]                       # Enter down, up
        else:
            raw = ch.encode("utf-16-le")
            for i in range(0, len(raw), 2):
                unit = raw[i] | raw[i + 1] << 8
                events += [(0, unit, 4), (0, unit, 6)]                    # letter down, up
    batch = (INPUT * len(events))()
    for item, (vk, scan, flags) in zip(batch, events):
        item.type = 1
        item.u.key = KEY(vk, scan, flags, 0, 0)
    if "--sizes" in sys.argv:
        return ctypes.sizeof(INPUT), len(events)
    sent = ctypes.windll.user32.SendInput(len(events), batch, ctypes.sizeof(INPUT))
    if sent != len(events):
        print("  Windows blocked the typing. Is the window in front running as administrator?")


MAC_SCRIPT = """on run argv
set words_to_type to item 1 of argv
set press_return to item 2 of argv
tell application "System Events"
keystroke words_to_type
if press_return is "yes" then key code 36
end tell
end run"""


def type_mac(text):
    done = subprocess.run(["osascript", "-e", MAC_SCRIPT, text.rstrip("\n"), "yes" if text.endswith("\n") else "no"], capture_output=True, text=True)
    if done.returncode:
        print("  Your Mac blocked the typing. Open System Settings > Privacy & Security > Accessibility,")
        print("  turn on Terminal, then run this again. (" + done.stderr.strip() + ")", flush=True)


def type_linux(text):
    subprocess.run(["xdotool", "type", "--", text], check=False)


def type_text(text):
    if os.environ.get("HS_TEST_RELAY"):
        print("TYPED " + json.dumps(text), flush=True)
    elif sys.platform == "win32":
        type_windows(text)
    elif sys.platform == "darwin":
        type_mac(text)
    else:
        type_linux(text)


# ---- a very small MQTT client -------------------------------------------
def field(s):
    b = s.encode()
    return struct.pack("!H", len(b)) + b


def packet(kind, body):
    n, size = len(body), b""
    while True:
        n, d = divmod(n, 128)
        size += bytes([d | (128 if n else 0)])
        if not n:
            return bytes([kind]) + size + body


def read_exact(sock, n):
    out = b""
    while len(out) < n:
        part = sock.recv(n - len(out))
        if not part:
            raise ConnectionError("closed")
        out += part
    return out


def read_packet(sock):
    kind = read_exact(sock, 1)[0]
    n = shift = 0
    while True:
        d = read_exact(sock, 1)[0]
        n |= (d & 127) << shift
        shift += 7
        if not d & 128:
            break
        if shift > 21:
            raise ConnectionError("bad packet")
    return kind, read_exact(sock, n) if n else b""


seen, lock = [], threading.Lock()


def handle(body):
    n = struct.unpack("!H", body[:2])[0]
    try:
        m = json.loads(body[2 + n:])
        gesture, mid = m["gesture"], str(m["id"])
    except (ValueError, KeyError, TypeError):
        return
    if not isinstance(gesture, str) or gesture not in WORDS:
        return
    with lock:                                   # each relay delivers a copy; type it once
        if mid in seen:
            return
        seen.append(mid)
        del seen[:-60]
        print("  " + WORDS[gesture], flush=True)
        type_text(WORDS[gesture] + ("\n" if NEW_LINE else " "))


def listen(host, port, secure):
    topic, told = "hand-skeleton/v1/" + CODE, False
    while True:
        try:
            sock = socket.create_connection((host, port), timeout=10)
            if secure:
                context = ssl.create_default_context()
                if sys.platform == "darwin" and os.path.exists("/etc/ssl/cert.pem"):
                    context.load_verify_locations("/etc/ssl/cert.pem")     # some Mac Pythons come without certificates
                sock = context.wrap_socket(sock, server_hostname=host)
            me = "hs-py-" + os.urandom(6).hex()
            sock.sendall(packet(0x10, field("MQTT") + bytes([4, 2]) + struct.pack("!H", 30) + field(me)))
            kind, body = read_packet(sock)
            if kind != 0x20 or body[1] != 0:
                raise ConnectionError("refused")
            sock.sendall(packet(0x82, b"\x00\x01" + field(topic + "/gesture") + b"\x00"))
            print("Connected to " + host, flush=True)
            told, alive = False, threading.Event()

            def hello():                         # tells the headset that a computer is listening
                try:
                    while not alive.is_set():
                        sock.sendall(packet(0x30, field(topic + "/computer") + b'{"here":1}') + b"\xc0\x00")
                        alive.wait(4)
                except OSError:
                    pass

            sock.settimeout(20)
            threading.Thread(target=hello, daemon=True).start()
            try:
                while True:
                    kind, body = read_packet(sock)
                    if kind & 0xF0 == 0x30:
                        handle(body)
            finally:
                alive.set()
                sock.close()
        except (OSError, ConnectionError) as err:
            if not told:
                print("Can't reach " + host + " right now, retrying. (" + str(err) + ")", flush=True)
                told = True
            time.sleep(4)


if __name__ == "__main__":
    CODE = "".join(c for c in CODE.upper() if c.isalpha())[:6]
    print("Hand Skeleton typing. Code: " + CODE)
    print("Click into the window you want to type in, then make a gesture. Close this window to stop.\n")
    for relay in RELAYS:
        threading.Thread(target=listen, args=relay, daemon=True).start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass

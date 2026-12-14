"""The needle dial (servo on the SparkFun Servo pHAT) and the two Qwiic buttons, over I2C.

python hardware.py scan              list what's on the I2C bus
python hardware.py dial              center the needle, then visit each bin
python hardware.py dial --angle 60   hold one angle (attach the horn pointing straight up)
python hardware.py buttons           press test: prints yes / no and lights the buttons

Each part is optional: whichbin.py keeps running if one is missing.
"""
import argparse
import math
import threading
import time

import config

# settings live in config.py; these defaults apply when an older config.py lacks them
DEFAULTS = {
    "I2C_BUS": 1, "DIAL_ENABLED": True, "SERVO_HAT_ADDRESS": 0x40, "SERVO_CHANNEL": 0,
    "DIAL_CENTER": 60, "DIAL_SPAN": 30, "DIAL_ORDER": ("compost", "paper", "bottles", "trash"),
    "DIAL_REVERSE": False, "DIAL_TRIM": 0, "DIAL_MIN": 0, "DIAL_MAX": 120, "DIAL_SPEED": 300,
    "BUTTON_YES": 0x6F, "BUTTON_NO": 0x6E, "BUTTON_IDLE_GLOW": 12,
}


def C(name):
    return getattr(config, name, DEFAULTS[name])


NAMES = {
    0x40: "Servo pHAT (needle)",
    0x70: "Servo pHAT all-call address (ignore)",
    0x6F: "Qwiic button, factory address",
    0x6E: "Qwiic button, changed address",
}


class Bus:
    """One I2C bus shared by every part. The lock keeps two threads from mixing up addresses."""

    def __init__(self, smbus):
        self.smbus, self.lock = smbus, threading.Lock()

    @classmethod
    def open(cls):
        try:
            from smbus2 import SMBus
            return cls(SMBus(C("I2C_BUS")))
        except Exception as e:
            print(f"i2c: off ({type(e).__name__}: {e}). Needle and Qwiic buttons disabled.")
            print("i2c: fix with  pip install smbus2  and check I2C is on (sudo raspi-config).")
            return None

    def read(self, addr, reg):
        with self.lock:
            return self.smbus.read_byte_data(addr, reg)

    def write(self, addr, reg, value):
        with self.lock:
            self.smbus.write_byte_data(addr, reg, value)

    def write_word(self, addr, reg, value):
        with self.lock:
            self.smbus.write_word_data(addr, reg, value)

    def write_block(self, addr, reg, data):
        with self.lock:
            self.smbus.write_i2c_block_data(addr, reg, list(data))

    def present(self, addr):
        try:
            with self.lock:
                self.smbus.read_byte(addr)
            return True
        except OSError:
            return False


class Dial:
    """Servo needle. A background thread eases it toward its target, so calls never block."""

    MODE1, MODE2, PRESCALE, LED0 = 0x00, 0x01, 0xFE, 0x06

    def __init__(self, bus, enabled=True):
        self.bus, self.ok, self.alive = bus, False, False
        self.addr, self.ch = C("SERVO_HAT_ADDRESS"), C("SERVO_CHANNEL")
        self.angle = self.target = self.start = float(C("DIAL_CENTER"))
        self.mode, self.t0, self.arrived = "hold", time.monotonic(), None
        self.lock = threading.Lock()
        if not enabled or not C("DIAL_ENABLED"):
            print("dial: off")
            return
        if bus is None:
            return
        try:
            bus.write(self.addr, self.MODE1, 0x10)                     # sleep, so the prescaler can change
            bus.write(self.addr, self.PRESCALE, round(25e6 / (4096 * 50)) - 1)   # 50 Hz servo pulses
            bus.write(self.addr, self.MODE1, 0x00)
            time.sleep(0.005)
            bus.write(self.addr, self.MODE1, 0xA0)                     # restart, auto-increment
            bus.write(self.addr, self.MODE2, 0x04)
            self._pulse(self.angle)
        except OSError as e:
            print(f"dial: off (no Servo pHAT at 0x{self.addr:02X}: {e}).")
            print("dial: check its Qwiic cable and that its own USB-C power is plugged in.")
            return
        self.ok = self.alive = True
        print("dial: on")
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def bin_angle(self, b):
        i = C("DIAL_ORDER").index(b)                                  # 0 = leftmost section of the art
        right = (i - (len(C("DIAL_ORDER")) - 1) / 2) * C("DIAL_SPAN")   # degrees right of straight up
        return C("DIAL_CENTER") + (right if C("DIAL_REVERSE") else -right)

    def _pulse(self, angle):
        a = min(max(angle + C("DIAL_TRIM"), C("DIAL_MIN")), C("DIAL_MAX"))
        ms = 1.0 + a / 90.0                       # same scale as Lab 4's pi_servo_hat test, so 60 = center
        ticks = int(round(ms / 20.0 * 4096))
        self.bus.write_block(self.addr, self.LED0 + 4 * self.ch, [0, 0, ticks & 0xFF, ticks >> 8])

    def _set(self, mode, target):
        with self.lock:
            self.mode, self.target, self.start = mode, float(target), self.angle
            self.t0, self.arrived = time.monotonic(), None

    def home(self):
        self._set("hold", C("DIAL_CENTER"))

    def look(self):                               # quick wiggle while it scans
        self._set("look", C("DIAL_CENTER"))

    def ask(self):                                # slow sway while it waits for a button
        self._set("ask", C("DIAL_CENTER"))

    def point(self, b):
        if b in C("DIAL_ORDER"):
            self._set("point", self.bin_angle(b))
        else:
            self.home()

    def hold(self, angle):
        self._set("hold", angle)

    def _goal(self, now):
        with self.lock:
            mode, target, t, arrived = self.mode, self.target, now - self.t0, self.arrived
        if mode == "look":
            return target + 14 * math.sin(2 * math.pi * 1.6 * t)
        if mode == "ask":
            return target + 5 * math.sin(2 * math.pi * 0.7 * t)
        if mode == "point" and arrived is not None:             # small settle wobble after landing
            tau = now - arrived
            return target + 4 * math.exp(-6 * tau) * math.sin(2 * math.pi * 4 * tau)
        return target

    def _run(self):
        dt = 0.02
        while self.alive:
            now = time.monotonic()
            goal = self._goal(now)
            step = C("DIAL_SPEED") * dt
            new = self.angle + max(-step, min(step, goal - self.angle))
            if abs(new - self.angle) > 0.05:
                try:
                    self._pulse(new)
                except OSError:
                    pass
                self.angle = new
            with self.lock:
                if self.mode == "point" and self.arrived is None and abs(self.angle - self.target) < 1:
                    self.arrived = now
            time.sleep(dt)

    def close(self):
        if not self.ok:
            return
        self.home()
        t0 = time.monotonic()
        while abs(self.angle - C("DIAL_CENTER")) > 1 and time.monotonic() - t0 < 1.5:
            time.sleep(0.02)
        self.alive = False
        self.thread.join(1)
        try:
            self.bus.write_block(self.addr, self.LED0 + 4 * self.ch, [0, 0, 0, 0x10])   # stop driving the servo
        except OSError:
            pass


class Buttons:
    """Green (Yes) and red (No) SparkFun Qwiic Buttons, with their LEDs as cues."""

    ID, STATUS, BRIGHT, GRAN, CYCLE, OFF = 0x00, 0x03, 0x19, 0x1A, 0x1B, 0x1D

    def __init__(self, bus, enabled=True):
        self.bus, self.found = bus, {}
        if not enabled:
            print("buttons: off")
            return
        if bus is None:
            return
        for word, addr in (("yes", C("BUTTON_YES")), ("no", C("BUTTON_NO"))):
            try:
                if bus.read(addr, self.ID) == 0x5D:
                    self.found[word] = addr
                    continue
            except OSError:
                pass
            print(f"buttons: no '{word}' button at 0x{addr:02X} (python hardware.py scan to check)")
        if self.found:
            print("buttons: " + ", ".join(f"{w} at 0x{a:02X}" for w, a in self.found.items()))
        self.idle()

    @property
    def ok(self):
        return bool(self.found)

    def _led(self, addr, bright, cycle=0, off=0, gran=1):
        try:
            self.bus.write(addr, self.BRIGHT, bright)
            self.bus.write_word(addr, self.CYCLE, cycle)
            self.bus.write_word(addr, self.OFF, off)
            self.bus.write(addr, self.GRAN, gran)
        except OSError:
            pass

    def clear(self):
        for addr in self.found.values():
            try:
                st = self.bus.read(addr, self.STATUS)
                self.bus.write(addr, self.STATUS, st & ~0x07)
            except OSError:
                pass

    def idle(self):
        for addr in self.found.values():
            self._led(addr, C("BUTTON_IDLE_GLOW"))

    def ask(self):                                 # pulse both, and forget any old presses
        self.clear()
        for addr in self.found.values():
            self._led(addr, 255, 900, 150, 10)

    def off(self):
        for addr in self.found.values():
            self._led(addr, 0)

    def pressed(self):
        for word, addr in self.found.items():
            try:
                st = self.bus.read(addr, self.STATUS)
            except OSError:
                continue
            if st & 0x06:                          # held now, or clicked since the last check
                t0 = time.monotonic()
                while time.monotonic() - t0 < 2:   # wait for release so one press counts once
                    try:
                        if not self.bus.read(addr, self.STATUS) & 0x04:
                            break
                    except OSError:
                        break
                    time.sleep(0.02)
                self.clear()
                for other in self.found.values():
                    self._led(other, 255 if other == addr else 0)
                return word
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["scan", "dial", "buttons"])
    ap.add_argument("--angle", type=float, help="dial: hold this servo angle (0-120, center 60)")
    args = ap.parse_args()
    bus = Bus.open()
    if bus is None:
        return
    if args.part == "scan":
        found = [a for a in range(0x03, 0x78) if bus.present(a)]
        if not found:
            print("nothing on the I2C bus: check the Qwiic cables")
        for a in found:
            print(f"0x{a:02X}  {NAMES.get(a, '?')}")
        if C("BUTTON_YES") == C("BUTTON_NO") or (0x6F in found and 0x6E not in found):
            print("\nOnly one button address shows. Both buttons ship as 0x6F: connect just the red one and run")
            print("Lab 4's qwiic_button_ex6_changeI2CAddress.py to move it to 0x6E.")
        return
    if args.part == "dial":
        dial = Dial(bus)
        if not dial.ok:
            return
        try:
            if args.angle is not None:
                dial.hold(args.angle)
                print(f"holding {args.angle:.0f} degrees. Attach the horn now. Ctrl+C to stop.")
                while True:
                    time.sleep(1)
            print("center (straight up)")
            dial.home()
            time.sleep(2)
            for b in C("DIAL_ORDER"):
                print(f"{b:8s} {dial.bin_angle(b):5.0f} degrees")
                dial.point(b)
                time.sleep(2)
            dial.home()
            time.sleep(1)
            print("\nIf the needle went right for compost, set DIAL_REVERSE = True in config.py.")
            print("If center isn't straight up, run with --angle 60 and re-seat the horn.")
        except KeyboardInterrupt:
            pass
        finally:
            dial.close()
        return
    buttons = Buttons(bus)
    if not buttons.ok:
        return
    buttons.ask()
    print("press the buttons (30 s, Ctrl+C to stop)")
    t0 = time.monotonic()
    try:
        while time.monotonic() - t0 < 30:
            w = buttons.pressed()
            if w:
                print(w)
                time.sleep(0.3)
                buttons.ask()
            time.sleep(0.02)
    except KeyboardInterrupt:
        pass
    finally:
        buttons.off()


if __name__ == "__main__":
    main()

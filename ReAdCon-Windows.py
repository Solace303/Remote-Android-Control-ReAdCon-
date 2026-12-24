import os
import re
import subprocess
import threading
import time

from pynput import keyboard, mouse

# ---------------- CONFIG ----------------
DEVICE_WIDTH = 1080
DEVICE_HEIGHT = 1920
WINDOW_WIDTH = 540
WINDOW_HEIGHT = 960
ADB_PORT = 5555

if os.name == "nt":
    CONFIG_DIR = os.environ.get("APPDATA", os.path.expanduser("~"))
    DEVICE_FILE = os.path.join(CONFIG_DIR, "ReadCon", "devices.txt")
else:
    DEVICE_FILE = os.path.join(
        os.path.expanduser("~"), ".config", "readcon", "devices.txt"
    )
# ---------------------------------------


# ---------- DEVICE HELPERS ----------
def run(args):
    """Run a command without relying on the operating system's shell."""
    return subprocess.check_output(args, text=True, errors="ignore")


def get_usb_device():
    out = run(["adb", "devices"])
    for line in out.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] == "device":
            return fields[0]
    return None


def get_device_ip(device):
    out = run([
        "adb", "-s", device, "shell",
        "ip", "addr", "show", "wlan0",
    ])
    match = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", out)
    return match.group(1) if match else None


def get_imei(device):
    try:
        out = run([
            "adb", "-s", device, "shell",
            "service", "call", "iphonesubinfo", "1",
        ])
        digits = "".join(re.findall(r"\d+", out))
        return digits or "UNKNOWN"
    except subprocess.CalledProcessError:
        return "UNKNOWN"


def save_device(name, ip, imei):
    entry = f"{name}|{ip}|{imei}"
    os.makedirs(os.path.dirname(DEVICE_FILE), exist_ok=True)

    with open(DEVICE_FILE, "a+", encoding="utf-8") as file:
        file.seek(0)
        if entry in file.read():
            print("⚠️  already saved device")
            return False
        file.write(entry + "\n")

    print("✅ Device saved")
    return True


def load_devices():
    if not os.path.exists(DEVICE_FILE):
        return []

    with open(DEVICE_FILE, "r", encoding="utf-8") as file:
        return [line.strip().split("|") for line in file if line.strip()]


# ---------- SCRCPY ----------
def start_scrcpy(device):
    subprocess.Popen([
        "scrcpy",
        "-s", device,
        "--window-title", "Readcon",
        "--window-width", str(WINDOW_WIDTH),
        "--window-height", str(WINDOW_HEIGHT),
        "--always-on-top",
    ])


# ---------- INPUT CONTROL ----------
def on_click(x, y, button, pressed, device):
    if pressed:
        dx = int(x * (DEVICE_WIDTH / WINDOW_WIDTH))
        dy = int(y * (DEVICE_HEIGHT / WINDOW_HEIGHT))
        subprocess.run([
            "adb", "-s", device, "shell",
            "input", "tap", str(dx), str(dy),
        ])


def on_press(key, device):
    try:
        if key == keyboard.KeyCode.from_char("="):
            subprocess.run([
                "adb", "-s", device, "shell", "input", "keyevent", "24",
            ])
        elif key == keyboard.KeyCode.from_char("-"):
            subprocess.run([
                "adb", "-s", device, "shell", "input", "keyevent", "25",
            ])
        elif key == keyboard.Key.f6:
            subprocess.run([
                "adb", "-s", device, "shell", "input", "keyevent", "26",
            ])
    except Exception:
        pass


# ---------- MODES ----------
def connect_new_device():
    device = get_usb_device()
    if not device:
        print("❌ No USB device detected")
        return

    print(f"📱 USB device: {device}")

    # Read USB-only information before switching ADB to TCP/IP mode.
    ip = get_device_ip(device)
    if not ip:
        print("❌ Failed to get device IP")
        return

    imei = get_imei(device)

    run(["adb", "-s", device, "tcpip", str(ADB_PORT)])
    time.sleep(1)

    run(["adb", "connect", f"{ip}:{ADB_PORT}"])

    save_device(device, ip, imei)
    launch(device=f"{ip}:{ADB_PORT}")


def connect_old_device():
    devices = load_devices()
    if not devices:
        print("❌ No saved devices")
        return

    print("\nSaved devices:")
    for i, device in enumerate(devices):
        print(f"{i + 1}. {device[0]} @ {device[1]}")

    choice = int(input("Select device: ")) - 1
    name, ip, imei = devices[choice]

    run(["adb", "connect", f"{ip}:{ADB_PORT}"])
    launch(device=f"{ip}:{ADB_PORT}")


def launch(device):
    scrcpy_thread = threading.Thread(target=start_scrcpy, args=(device,))
    scrcpy_thread.start()

    mouse_listener = mouse.Listener(
        on_click=lambda x, y, button, pressed: on_click(
            x, y, button, pressed, device
        )
    )
    keyboard_listener = keyboard.Listener(
        on_press=lambda key: on_press(key, device)
    )

    mouse_listener.start()
    keyboard_listener.start()

    mouse_listener.join()
    keyboard_listener.join()


def exit_program():
    print("Exiting...")
    os._exit(0)


# ---------- MAIN ----------
if __name__ == "__main__":
    while True:
        print("""
    1. Connect new device
    2. Connect old device
    3. Exit Program
    """)

        option = input("Select option: ").strip()

        try:
            if option == "1":
                connect_new_device()
            elif option == "2":
                connect_old_device()
            elif option == "3":
                exit_program()
            else:
                print("Invalid option")
                continue
        except Exception as error:
            print(f"Error: {error}")
            continue

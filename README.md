```markdown
# Remote Android Control (ReAdCon)

ReAdCon is a Linux Python program for connecting to an Android device over USB,
switching ADB to wireless TCP/IP mode, and opening a `scrcpy` window. It also
listens for mouse and keyboard input to send taps and selected key presses to
the connected device.

## How it works

1. **Connect new device** looks for a USB-connected Android device using ADB.
   It switches that device to TCP/IP mode on port `5555`, reads its Wi-Fi IP
   address, connects over Wi-Fi, and saves the device details in
   `~/.config/readcon/devices.txt`.
2. **Connect old device** lists saved entries, reconnects to the selected
   device at port `5555`, and starts the control session.
3. A control session starts `scrcpy` and listens for mouse and keyboard events.
   The `=` key sends volume up, `-` sends volume down, and `F6` sends the
   Android power key event. Mouse clicks are scaled using the configured
   1080x1920 device and 540x960 window dimensions.

The program uses Android Debug Bridge (ADB) for device commands and `scrcpy`
for screen mirroring. `scrcpy` manages its Android-side server; a separate
`scrcpy-server` download is not required.

## Requirements

- Linux with a graphical desktop session
- Python 3 and `pip`
- ADB (`adb`)
- scrcpy (`scrcpy`)
- A USB cable for first-time setup, and a Wi-Fi network shared by the computer
  and Android device
- Python package listed in [`requirements.txt`](requirements.txt)

## Installation (Ubuntu/Debian)

Install the system tools and Python virtual-environment support: and Clone the repository then enter its directory:

```bash
sudo apt update
sudo apt install adb scrcpy python3 python3-pip python3-venv
git clone https://github.com/Solace303/Remote-Android-Control-ReAdCon-.git
cd Remote-Android-Control-ReAdCon-
```

Create and activate a virtual environment, then install the Python dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` contains the third-party Python modules imported by the
project. Modules from Python's standard library do not need to be installed
with pip.

## Prepare an Android device

1. Enable **Developer options** and **USB debugging** on the Android device.
2. Connect it to the computer using USB and accept the debugging authorization
   prompt on the device.
3. Confirm ADB can see it:

   ```bash
   adb devices
   ```

   The device should appear with the state `device`, not `unauthorized`.
4. Ensure the device and computer are connected to the same Wi-Fi network.

## Run

From the repository directory, with the virtual environment active:

```bash
python Readcon6.py
```

Select `1` to connect a USB device for the first time, `2` to reconnect a
previously saved device, or `3` to exit. Keep the graphical desktop session
available so the `scrcpy` window can open. To leave a control session, press
Ctrl+C in the terminal running the program.

## Saved device data

The program creates `~/.config/readcon/devices.txt` when a device is saved.
Each line contains the device name, IP address, and IMEI separated by `|`.
This file is local runtime data and is not required to launch the program; it
is created by option `1` and read by option `2`.



## Installation on Windows

1. Install Python 3 from [python.org](https://www.python.org/downloads/windows/).
   Enable **Add Python to PATH** during installation.
2. Download [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools)
   and extract the folder containing `adb.exe`.
3. Download a Windows release of
   [scrcpy](https://github.com/Genymobile/scrcpy/releases) and extract it.
4. Add the folders containing `adb.exe` and `scrcpy.exe` to your Windows
   `PATH`, then open a new PowerShell window.
5. Connect the Android device by USB. Install its USB driver if Windows does
   not recognize it. Enable USB debugging and accept the debugging prompt.

Check that Windows can find both tools:

```powershell
adb version
scrcpy --version
adb devices
```

From the repository folder, create the Python environment and install the
project dependency:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the program:

```powershell
.\.venv\Scripts\python.exe .\Readcon6.py
```

If `adb` or `scrcpy` is not recognized, check that its containing folder is
in `PATH`, then open a new PowerShell window. When connecting on a different
Wi-Fi network, connect the phone over USB and choose option `1` again to read
its current IP address.


`requirements.txt` does not need a Windows-specific change; the existing `pynput` dependency is cross-platform.


## Troubleshooting

- **`adb` or `scrcpy` not found:** install the system packages above and verify
  `adb version` and `scrcpy --version` work in the terminal.
- **No USB device detected:** check the cable, enable USB debugging, accept the
  authorization prompt, and confirm the device appears in `adb devices`.
- **Wireless reconnect fails:** option `1` must first switch the phone to ADB
  TCP/IP mode. Check that the phone is still on the same Wi-Fi network and
  that the network allows devices to communicate with each other.
- **`scrcpy` cannot open a window:** run the program from a logged-in graphical
  desktop session, not a headless shell.
- **Python cannot import `pynput`:** activate `.venv` and run
  `python -m pip install -r requirements.txt` again.

## Notes and limitations

- The program currently assumes an Android display size of 1080x1920 and a
  scrcpy window size of 540x960. If the device or window dimensions differ,
  tap coordinates may not line up.
- Mouse and keyboard listeners are global while a control session is running.
  Mouse coordinates are currently treated as if the scrcpy window starts at
  the desktop's top-left corner, and clicks are not restricted to that window.
  Use the program in a trusted desktop session and be aware of this coordinate
  mapping limitation.
- Android may restrict access to the IMEI. Saving the device does not depend on
  IMEI access; unavailable values are recorded as `UNKNOWN`.
- Wireless ADB on port `5555` should only be used on a trusted network.


Also create `requirements.txt` with this line:

```text
pynput>=1.7.6
```

```


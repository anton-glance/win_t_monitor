"""Temperature Monitor — Windows 11 system tray app.

Shows CPU and GPU temperatures as color-coded icons in the taskbar.
Requires administrator privileges to read hardware sensors.
"""

import ctypes
import os
import sys

MUTEX_NAME = "Global\\TempMonitorSingleInstance"


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def elevate():
    """Re-launch this script with administrator privileges."""
    if getattr(sys, "frozen", False):
        executable = sys.executable
        params = ""
    else:
        executable = sys.executable
        params = f'"{os.path.abspath(__file__)}"'

    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", executable, params, None, 1
    )
    sys.exit(0)


def show_error(message):
    ctypes.windll.user32.MessageBoxW(
        0, message, "Temperature Monitor - Error", 0x10
    )


def acquire_single_instance():
    """Create a named mutex to prevent multiple instances. Returns handle or None."""
    handle = ctypes.windll.kernel32.CreateMutexW(None, True, MUTEX_NAME)
    last_error = ctypes.windll.kernel32.GetLastError()
    ERROR_ALREADY_EXISTS = 183
    if last_error == ERROR_ALREADY_EXISTS:
        ctypes.windll.kernel32.CloseHandle(handle)
        return None
    return handle


def main():
    if not is_admin():
        elevate()

    mutex = acquire_single_instance()
    if mutex is None:
        show_error("Temperature Monitor is already running.\n\nCheck the system tray (^ arrow in taskbar).")
        sys.exit(0)

    try:
        from sensor_reader import SensorReader
        from tray_app import TrayApp

        reader = SensorReader()
        try:
            app = TrayApp(reader)
            app.run()
        finally:
            reader.close()

    except Exception as e:
        show_error(f"Temperature Monitor failed:\n\n{e}")
        sys.exit(1)
    finally:
        ctypes.windll.kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    main()

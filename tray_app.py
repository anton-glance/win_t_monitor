"""System tray application with two temperature icons."""

import threading
import pystray
from config import UPDATE_INTERVAL, CPU_THRESHOLDS, GPU_THRESHOLDS
from icon_renderer import render_icon
from sensor_reader import SensorReader


class TrayApp:
    """Manages two system tray icons for CPU and GPU temperatures."""

    def __init__(self, sensor_reader: SensorReader):
        self._reader = sensor_reader
        self._stop_event = threading.Event()
        self._cpu_temp = None
        self._gpu_temp = None

        # Create initial icons with C/G labels
        cpu_image = render_icon(None, CPU_THRESHOLDS, label="CPU")
        gpu_image = render_icon(None, GPU_THRESHOLDS, label="GPU")

        self._cpu_icon = pystray.Icon(
            name="cpu_temp",
            icon=cpu_image,
            title="CPU: --°C",
            menu=self._build_menu(),
        )
        self._gpu_icon = pystray.Icon(
            name="gpu_temp",
            icon=gpu_image,
            title="GPU: --°C",
            menu=self._build_menu(),
        )

    def _build_menu(self):
        return pystray.Menu(
            pystray.MenuItem(self._info_text, None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Refresh Now", self._on_refresh),
            pystray.MenuItem("Exit", self._on_exit),
        )

    def _info_text(self, _item=None):
        cpu = f"{int(round(self._cpu_temp))}°C" if self._cpu_temp is not None else "--"
        gpu = f"{int(round(self._gpu_temp))}°C" if self._gpu_temp is not None else "--"
        return f"CPU: {cpu}  |  GPU: {gpu}"

    def _on_refresh(self, icon=None, item=None):
        self._update_temps()

    def _on_exit(self, icon=None, item=None):
        self._stop_event.set()
        try:
            self._gpu_icon.stop()
        except Exception:
            pass
        try:
            self._cpu_icon.stop()
        except Exception:
            pass

    def _update_temps(self):
        """Read sensors and update both tray icons."""
        temps = self._reader.read_temps()
        self._cpu_temp = temps["cpu_temp"]
        self._gpu_temp = temps["gpu_temp"]

        # Update CPU icon
        self._cpu_icon.icon = render_icon(self._cpu_temp, CPU_THRESHOLDS, label="CPU")
        cpu_title = (
            f"CPU: {int(round(self._cpu_temp))}°C"
            if self._cpu_temp is not None
            else "CPU: --"
        )
        self._cpu_icon.title = cpu_title

        # Update GPU icon
        self._gpu_icon.icon = render_icon(self._gpu_temp, GPU_THRESHOLDS, label="GPU")
        gpu_title = (
            f"GPU: {int(round(self._gpu_temp))}°C"
            if self._gpu_temp is not None
            else "GPU: --"
        )
        self._gpu_icon.title = gpu_title

        # Rebuild menus so the info line refreshes
        menu = self._build_menu()
        self._cpu_icon.menu = menu
        self._gpu_icon.menu = menu

    def _update_loop(self):
        """Background thread: poll sensors every UPDATE_INTERVAL seconds."""
        while not self._stop_event.is_set():
            try:
                self._update_temps()
            except Exception:
                pass
            self._stop_event.wait(UPDATE_INTERVAL)

    def run(self):
        """Run the tray app (blocks until exit)."""
        # Run both icons in separate threads
        cpu_thread = threading.Thread(target=self._cpu_icon.run, daemon=True)
        gpu_thread = threading.Thread(target=self._gpu_icon.run, daemon=True)
        cpu_thread.start()
        gpu_thread.start()

        # Start the update loop in another thread
        update_thread = threading.Thread(target=self._update_loop, daemon=True)
        update_thread.start()

        # Block main thread until exit is requested
        self._stop_event.wait()

    def stop(self):
        self._on_exit()

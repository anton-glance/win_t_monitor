"""Hardware temperature sensor reader using LibreHardwareMonitor."""

import ctypes
import os
import sys


def _setup_dll_path():
    """Ensure the .NET DLLs can be found when running as a frozen exe."""
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    dll_dir = os.path.join(base, "HardwareMonitor", "lib")
    if os.path.isdir(dll_dir):
        os.environ["HARDWAREMONITOR_LIB"] = dll_dir
        # Also add to PATH so CLR can resolve the assemblies
        os.environ["PATH"] = dll_dir + os.pathsep + os.environ.get("PATH", "")


class SensorReader:
    """Reads CPU and GPU temperatures via LibreHardwareMonitor."""

    def __init__(self):
        self._computer = None
        self._init_hardware()

    def _init_hardware(self):
        _setup_dll_path()
        try:
            from HardwareMonitor.Hardware import (
                Computer,
                IVisitor,
                SensorType,
                HardwareType,
            )
        except ImportError:
            self._show_error(
                "HardwareMonitor package not found.\n"
                "Run: pip install HardwareMonitor"
            )
            sys.exit(1)

        self._SensorType = SensorType
        self._HardwareType = HardwareType

        self._computer = Computer()
        self._computer.IsCpuEnabled = True
        self._computer.IsGpuEnabled = True
        self._computer.Open()

    def read_temps(self):
        """Read current CPU and GPU temperatures.

        Returns dict with 'cpu_temp' and 'gpu_temp' (float or None).
        """
        result = {"cpu_temp": None, "gpu_temp": None}

        if self._computer is None:
            return result

        try:
            for hw in self._computer.Hardware:
                hw.Update()

                # CPU temperature
                if hw.HardwareType in (
                    self._HardwareType.Cpu,
                ):
                    for sensor in hw.Sensors:
                        if sensor.SensorType == self._SensorType.Temperature:
                            name = sensor.Name.lower()
                            # Prefer package/tctl/tdie temps for Ryzen
                            if any(k in name for k in ["package", "tctl", "tdie"]):
                                if sensor.Value is not None and float(sensor.Value) > 0:
                                    result["cpu_temp"] = float(sensor.Value)
                                    break
                    # Fallback: first temperature sensor with a real value
                    if result["cpu_temp"] is None:
                        for sensor in hw.Sensors:
                            if (
                                sensor.SensorType == self._SensorType.Temperature
                                and sensor.Value is not None
                                and float(sensor.Value) > 0
                            ):
                                result["cpu_temp"] = float(sensor.Value)
                                break

                # GPU temperature
                if hw.HardwareType in (
                    self._HardwareType.GpuNvidia,
                    self._HardwareType.GpuAmd,
                    self._HardwareType.GpuIntel,
                ):
                    for sensor in hw.Sensors:
                        if sensor.SensorType == self._SensorType.Temperature:
                            name = sensor.Name.lower()
                            if "core" in name or "gpu" in name:
                                if sensor.Value is not None and float(sensor.Value) > 0:
                                    result["gpu_temp"] = float(sensor.Value)
                                    break
                    # Fallback: first temperature sensor with a real value
                    if result["gpu_temp"] is None:
                        for sensor in hw.Sensors:
                            if (
                                sensor.SensorType == self._SensorType.Temperature
                                and sensor.Value is not None
                                and float(sensor.Value) > 0
                            ):
                                result["gpu_temp"] = float(sensor.Value)
                                break

        except Exception:
            pass  # Return whatever we have

        return result

    def close(self):
        if self._computer is not None:
            try:
                self._computer.Close()
            except Exception:
                pass
            self._computer = None

    @staticmethod
    def _show_error(message):
        ctypes.windll.user32.MessageBoxW(
            0, message, "Temperature Monitor - Error", 0x10
        )

    @staticmethod
    def is_admin():
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except Exception:
            return False

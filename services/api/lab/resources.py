"""Observed process RSS and sampled board telemetry; unavailable fields stay null."""
import os
import subprocess
import sys
import threading
import time


def peak_rss():
    if os.name != 'nt':
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024))
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [(key, ctypes.c_size_t) for key in ['PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage', 'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage']]
    data = Counters(); data.cb = ctypes.sizeof(data)
    process = ctypes.windll.kernel32.GetCurrentProcess; process.restype = wintypes.HANDLE
    call = ctypes.windll.psapi.GetProcessMemoryInfo; call.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    if not call(process(), ctypes.byref(data), data.cb): return None
    return int(data.PeakWorkingSetSize)


class Telemetry:
    def __init__(self):
        self.samples = []; self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self.sample_loop, daemon=True)
        self.thread.start()

    def sample(self):
        try:
            result = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,power.draw,memory.used', '--format=csv,noheader,nounits', '--id=0'], capture_output=True, text=True, timeout=3)
            if result.returncode: return
            values = result.stdout.strip().split(',')
            def number(value):
                try: return float(value.strip())
                except ValueError: return None
            self.samples.append({'time_monotonic': time.monotonic(), 'gpu_utilization_percent': number(values[0]), 'board_power_watts': number(values[1]), 'board_memory_mib': number(values[2])})
        except (OSError, subprocess.TimeoutExpired): pass

    def sample_loop(self):
        while not self.stop_event.is_set():
            self.sample(); self.stop_event.wait(1)

    def close(self):
        self.stop_event.set(); self.thread.join(timeout=4); self.sample()
        utilization = [s['gpu_utilization_percent'] for s in self.samples if s['gpu_utilization_percent'] is not None]
        pairs = [(a, b) for a, b in zip(self.samples, self.samples[1:]) if a['board_power_watts'] is not None and b['board_power_watts'] is not None]
        energy = sum((b['time_monotonic'] - a['time_monotonic']) * (a['board_power_watts'] + b['board_power_watts']) / 2 for a, b in pairs) if pairs else None
        return {'cpu_peak_rss_bytes': peak_rss(), 'cpu_ram_method': 'OS process lifetime peak working set/RSS; cumulative across warm repeats, not per-stage delta',
                'gpu_utilization_mean_percent': sum(utilization) / len(utilization) if utilization else None,
                'gpu_utilization_max_percent': max(utilization) if utilization else None,
                'sampled_board_energy_joules': energy, 'cost_estimate': None,
                'resource_measurement_method': 'nvidia-smi GPU0 samples ~1s plus endpoint; board-level desktop/background power included; energy trapezoid over observed intervals only; CPU/system energy and tariff not measured',
                'resource_samples': self.samples}

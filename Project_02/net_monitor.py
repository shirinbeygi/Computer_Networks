
# برنامه نمایش زنده سرعت اینترنت (دانلود و آپلود)

import time
import collections
import tkinter as tk
from tkinter import ttk

import psutil
import matplotlib
matplotlib.use("TkAgg")  # نمایش نمودار داخل پنجره tkinter
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------- تنظیمات ----------
WINDOW_SECONDS = 60          # نمودار فقط ۶۰ ثانیه‌ی آخر را نشان بدهد
INTERVAL_MS = 1000           # هر ۱ ثانیه یک‌بار به‌روزرسانی
ALL = "All adapters (total)"  # گزینه‌ی مجموع همه کارت‌ها
COLOR_DOWN = "#1f77b4"       # آبی برای دانلود
COLOR_UP = "#ff7f0e"         # نارنجی برای آپلود


def pick_unit(value):
    """بر اساس بزرگی عدد، واحد مناسب را انتخاب می‌کند (bps, Kbps, Mbps, Gbps)"""
    if value >= 1e9:
        return "Gbps", 1e9
    if value >= 1e6:
        return "Mbps", 1e6
    if value >= 1e3:
        return "Kbps", 1e3
    return "bps", 1


def fmt(value):
    """عدد را به‌صورت متن خوانا برمی‌گرداند، مثلاً 2.35 Mbps"""
    unit, div = pick_unit(value)
    if div == 1:
        return f"{value:.0f} {unit}"
    return f"{value / div:.2f} {unit}"


class NetMonitor:
    def __init__(self, root):
        self.root = root
        root.title("Live Network Speed Monitor")
        root.geometry("900x560")

        # داده‌های ۶۰ ثانیه‌ی آخر (در ابتدا همه صفر)
        self.down_data = collections.deque([0.0] * WINDOW_SECONDS, maxlen=WINDOW_SECONDS)
        self.up_data = collections.deque([0.0] * WINDOW_SECONDS, maxlen=WINDOW_SECONDS)
        self.x = list(range(-WINDOW_SECONDS + 1, 1))  # محور زمان: -59 تا 0

        self.max_down = 0.0
        self.max_up = 0.0
        self.last_counters = None   # شمارنده‌ی ثانیه‌ی قبل
        self.last_time = None
        self.tick_count = 0

        self.build_ui()
        self.refresh_adapters(first_time=True)
        self.tick()

    # ---------- ساخت رابط کاربری ----------
    def build_ui(self):
        # نوار بالا: انتخاب کارت شبکه
        top = tk.Frame(self.root)
        top.pack(fill="x", padx=10, pady=(10, 0))
        tk.Label(top, text="کارت شبکه:", font=("Segoe UI", 11)).pack(side="left")
        self.combo = ttk.Combobox(top, state="readonly", width=45)
        self.combo.pack(side="left", padx=8)
        self.combo.bind("<<ComboboxSelected>>", self.on_adapter_change)
        self.status = tk.Label(top, text="", font=("Segoe UI", 10), fg="gray")
        self.status.pack(side="left", padx=10)

        # عدد لحظه‌ای و بیشترین مقدار
        info = tk.Frame(self.root)
        info.pack(fill="x", padx=10, pady=8)
        self.lbl_down = tk.Label(info, text="", font=("Segoe UI", 13, "bold"), fg=COLOR_DOWN)
        self.lbl_down.pack(anchor="w")
        self.lbl_up = tk.Label(info, text="", font=("Segoe UI", 13, "bold"), fg=COLOR_UP)
        self.lbl_up.pack(anchor="w")

        # نمودار
        fig = Figure(figsize=(9, 4.5), dpi=100)
        self.ax = fig.add_subplot(111)
        (self.line_down,) = self.ax.plot([], [], color=COLOR_DOWN, linewidth=2, label="Download")
        (self.line_up,) = self.ax.plot([], [], color=COLOR_UP, linewidth=2, label="Upload")
        self.ax.set_xlim(-WINDOW_SECONDS + 1, 0)
        self.ax.set_ylim(0, 1)
        self.ax.set_xlabel("Seconds ago")
        self.ax.set_ylabel("bps")
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(loc="upper left")
        fig.tight_layout()
        self.canvas = FigureCanvasTkAgg(fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ---------- مدیریت کارت‌های شبکه ----------
    def refresh_adapters(self, first_time=False):
        """لیست کارت‌های شبکه را به‌روز می‌کند (اگر کارت عوض شد خطا نمی‌دهد)"""
        try:
            names = sorted(psutil.net_io_counters(pernic=True).keys())
        except Exception:
            return
        values = [ALL] + names
        current = self.combo.get()
        self.combo["values"] = values

        if first_time or not current:
            self.combo.set(self.guess_default(names))
        # اگر کارت انتخاب‌شده دیگر وجود ندارد، همان نام می‌ماند و سرعت صفر نشان داده می‌شود

    def guess_default(self, names):
        """کارت فعالی که بیشترین داده را دریافت کرده به‌عنوان پیش‌فرض انتخاب می‌شود"""
        try:
            stats = psutil.net_if_stats()
            counters = psutil.net_io_counters(pernic=True)
            best, best_rx = None, -1
            for n in names:
                if "loopback" in n.lower():
                    continue
                if n in stats and stats[n].isup and counters[n].bytes_recv > best_rx:
                    best, best_rx = n, counters[n].bytes_recv
            if best:
                return best
        except Exception:
            pass
        return ALL

    def on_adapter_change(self, event=None):
        """وقتی کارت شبکه عوض شد، نمودار و ماکزیمم‌ها صفر می‌شوند"""
        for i in range(WINDOW_SECONDS):
            self.down_data[i] = 0.0
            self.up_data[i] = 0.0
        self.max_down = 0.0
        self.max_up = 0.0
        self.last_counters = None
        self.last_time = None

    # ---------- خواندن شمارنده‌ها ----------
    def read_counters(self):
        """مجموع بایت‌های دریافتی و ارسالی را برمی‌گرداند؛ اگر کارت نبود None"""
        pernic = psutil.net_io_counters(pernic=True)
        sel = self.combo.get()
        if sel == ALL:
            rx = tx = 0
            for name, c in pernic.items():
                if "loopback" in name.lower():
                    continue
                rx += c.bytes_recv
                tx += c.bytes_sent
            return rx, tx
        c = pernic.get(sel)
        if c is None:
            return None
        return c.bytes_recv, c.bytes_sent

    # ---------- حلقه‌ی اصلی (هر ثانیه) ----------
    def tick(self):
        down = up = 0.0
        try:
            self.tick_count += 1
            if self.tick_count % 5 == 0:
                self.refresh_adapters()

            now = time.monotonic()
            counters = self.read_counters()

            if counters is None:
                self.status.config(text="⚠ adapter not found", fg="red")
                self.last_counters = None
            else:
                self.status.config(text="● connected", fg="green")
                if self.last_counters is not None and self.last_time is not None:
                    dt = max(now - self.last_time, 0.001)
                    # max(0, ...) یعنی اگر شمارنده ریست شد، عدد منفی نشود
                    down = max(0, counters[0] - self.last_counters[0]) * 8 / dt
                    up = max(0, counters[1] - self.last_counters[1]) * 8 / dt
                self.last_counters = counters
                self.last_time = now

            self.down_data.append(down)
            self.up_data.append(up)
            self.max_down = max(self.max_down, down)
            self.max_up = max(self.max_up, up)

            self.update_labels(down, up)
            self.update_plot()
        except Exception:
            # هر خطای ناخواسته نادیده گرفته می‌شود تا برنامه هنگ نکند
            self.last_counters = None
        finally:
            # حتماً ثانیه‌ی بعد دوباره اجرا شود
            self.root.after(INTERVAL_MS, self.tick)

    def update_labels(self, down, up):
        self.lbl_down.config(text=f"⬇ Download:  now {fmt(down)}   |   max {fmt(self.max_down)}")
        self.lbl_up.config(text=f"⬆ Upload:  now {fmt(up)}   |   max {fmt(self.max_up)}")

    def update_plot(self):
        peak = max(max(self.down_data), max(self.up_data))
        unit, div = pick_unit(peak)  # واحد خودکار بر اساس بیشترین مقدار نمودار
        down_scaled = [v / div for v in self.down_data]
        up_scaled = [v / div for v in self.up_data]
        self.line_down.set_data(self.x, down_scaled)
        self.line_up.set_data(self.x, up_scaled)
        ymax = (peak / div) * 1.2
        self.ax.set_ylim(0, ymax if ymax > 0 else 1)
        self.ax.set_ylabel(unit)
        self.canvas.draw_idle()


if __name__ == "__main__":
    root = tk.Tk()
    app = NetMonitor(root)
    root.mainloop()

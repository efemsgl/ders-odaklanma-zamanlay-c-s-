"""
Modern Pomodoro Timer - Graphical User Interface (GUI)
Built with Python Tkinter and pomodoro_engine.py
"""

import tkinter as tk
from tkinter import messagebox, ttk
try:
    import winsound
except ImportError:
    winsound = None

from pomodoro_engine import PomodoroEngine, TimerMode, TimerState


class ModernPomodoroApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Modern Pomodoro Timer")
        self.root.geometry("520x720")
        self.root.minsize(480, 680)
        self.root.configure(bg="#0f172a")  # Slate 900

        # Initialize Engine
        self.engine = PomodoroEngine(
            work_minutes=25,
            short_break_minutes=5,
            long_break_minutes=15,
            long_break_interval=4
        )

        # Setup Engine Callbacks
        self.engine.on_tick = self.on_engine_tick
        self.engine.on_state_change = self.on_engine_state_change
        self.engine.on_mode_change = self.on_engine_mode_change
        self.engine.on_session_complete = self.on_engine_session_complete

        # UI Color Palette (Modern Dark Theme)
        self.colors = {
            "bg": "#0f172a",          # Deep slate background
            "card": "#1e293b",        # Card surface (slate 800)
            "card_hover": "#334155",  # Slate 700
            "text_primary": "#f8fafc",# Slate 50
            "text_secondary": "#94a3b8", # Slate 400
            "accent_work": "#7c3aed", # Vibrant violet
            "accent_break": "#06b6d4",# Cyan
            "accent_long": "#10b981", # Emerald
            "button_bg": "#3b82f6",   # Blue 500
            "button_hover": "#2563eb",# Blue 600
            "danger": "#ef4444",      # Red 500
            "success": "#22c55e",     # Green 500
            "border": "#334155"
        }

        self.setup_styles()
        self.create_widgets()
        
        # Timer loop timer ID
        self._timer_job = None
        self.start_timer_loop()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure scrollbar and general widgets
        style.configure("TScrollbar", background=self.colors["card"], troughcolor=self.colors["bg"], borderwidth=0)

    def create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=20)

        # Top Header Bar
        header_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        header_frame.pack(fill=tk.X, pady=(0, 16))

        title_label = tk.Label(
            header_frame,
            text="🍅 Modern Pomodoro",
            font=("Segoe UI", 18, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg"]
        )
        title_label.pack(side=tk.LEFT)

        settings_btn = tk.Button(
            header_frame,
            text="⚙️ Ayarlar",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["card"],
            activebackground=self.colors["card_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.open_settings_window
        )
        settings_btn.pack(side=tk.RIGHT)

        # Mode Selector Tabs Frame
        modes_frame = tk.Frame(main_frame, bg=self.colors["card"], bd=0)
        modes_frame.pack(fill=tk.X, pady=(0, 20))
        modes_frame.config(padx=4, pady=4)

        self.mode_buttons = {}
        for mode in [TimerMode.WORK, TimerMode.SHORT_BREAK, TimerMode.LONG_BREAK]:
            btn = tk.Button(
                modes_frame,
                text=mode.display_name,
                font=("Segoe UI", 10, "bold"),
                fg=self.colors["text_secondary"],
                bg=self.colors["card"],
                activebackground=self.colors["card_hover"],
                activeforeground=self.colors["text_primary"],
                bd=0,
                relief=tk.FLAT,
                padx=16,
                pady=8,
                cursor="hand2",
                command=lambda m=mode: self.switch_mode_explicit(m)
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X)
            self.mode_buttons[mode] = btn

        # Timer Card Frame
        timer_card = tk.Frame(main_frame, bg=self.colors["card"], bd=0)
        timer_card.pack(fill=tk.X, pady=(0, 20), ipady=16)

        # Status / Cycle info inside timer card
        self.status_label = tk.Label(
            timer_card,
            text="Odaklanma Zamanı",
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["accent_work"],
            bg=self.colors["card"]
        )
        self.status_label.pack(pady=(16, 8))

        # Main Time Display
        self.time_label = tk.Label(
            timer_card,
            text="25:00",
            font=("Segoe UI", 64, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["card"]
        )
        self.time_label.pack(pady=(0, 12))

        # Progress Bar Canvas
        self.progress_canvas = tk.Canvas(
            timer_card,
            height=6,
            bg=self.colors["bg"],
            highlightthickness=0,
            bd=0
        )
        self.progress_canvas.pack(fill=tk.X, padx=32, pady=(0, 16))
        self.update_progress_bar(0.0)

        # Controls Frame (Start/Pause, Reset, Skip)
        controls_frame = tk.Frame(timer_card, bg=self.colors["card"])
        controls_frame.pack(pady=(0, 12))

        self.reset_btn = tk.Button(
            controls_frame,
            text="🔄 Sıfırla",
            font=("Segoe UI", 10),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"],
            activebackground=self.colors["card_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=self.engine.reset
        )
        self.reset_btn.pack(side=tk.LEFT, padx=6)

        self.start_btn = tk.Button(
            controls_frame,
            text="▶ Başlat",
            font=("Segoe UI", 12, "bold"),
            fg="#ffffff",
            bg=self.colors["accent_work"],
            activebackground=self.colors["button_hover"],
            activeforeground="#ffffff",
            bd=0,
            padx=28,
            pady=10,
            cursor="hand2",
            command=self.engine.toggle
        )
        self.start_btn.pack(side=tk.LEFT, padx=6)

        self.skip_btn = tk.Button(
            controls_frame,
            text="⏭ Atla",
            font=("Segoe UI", 10),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"],
            activebackground=self.colors["card_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=self.engine.skip
        )
        self.skip_btn.pack(side=tk.LEFT, padx=6)

        # Stats bar
        self.stats_label = tk.Label(
            timer_card,
            text="Tamamlanan Pomodoro: 0 | Döngü: 0/4",
            font=("Segoe UI", 10),
            fg=self.colors["text_secondary"],
            bg=self.colors["card"]
        )
        self.stats_label.pack(pady=(4, 8))

        # Tasks Section Frame
        tasks_card = tk.Frame(main_frame, bg=self.colors["card"])
        tasks_card.pack(fill=tk.BOTH, expand=True, pady=(0, 0))

        tasks_header = tk.Frame(tasks_card, bg=self.colors["card"])
        tasks_header.pack(fill=tk.X, padx=16, pady=(12, 8))

        tk.Label(
            tasks_header,
            text="📋 Görevler",
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["card"]
        ).pack(side=tk.LEFT)

        # Add Task Input & Button
        task_input_frame = tk.Frame(tasks_card, bg=self.colors["card"])
        task_input_frame.pack(fill=tk.X, padx=16, pady=(0, 8))

        self.task_entry = tk.Entry(
            task_input_frame,
            font=("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            relief=tk.FLAT,
            bd=8
        )
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_task_btn = tk.Button(
            task_input_frame,
            text="Ekle",
            font=("Segoe UI", 9, "bold"),
            fg="#ffffff",
            bg=self.colors["button_bg"],
            activebackground=self.colors["button_hover"],
            activeforeground="#ffffff",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.add_task
        )
        add_task_btn.pack(side=tk.RIGHT)

        # Tasks Listbox with Scrollbar
        list_container = tk.Frame(tasks_card, bg=self.colors["card"])
        list_container.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))

        self.tasks_listbox = tk.Listbox(
            list_container,
            font=("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["text_primary"],
            selectbackground=self.colors["button_bg"],
            selectforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0
        )
        self.tasks_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tasks_listbox.bind("<Double-Button-1>", lambda e: self.toggle_task())

        task_scroll = tk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.tasks_listbox.yview)
        task_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tasks_listbox.config(yscrollcommand=task_scroll.set)

        # Tasks action buttons (Delete selected)
        task_actions = tk.Frame(tasks_card, bg=self.colors["card"])
        task_actions.pack(fill=tk.X, padx=16, pady=(0, 12))

        del_task_btn = tk.Button(
            task_actions,
            text="Seçili Görevi Sil",
            font=("Segoe UI", 9),
            fg=self.colors["danger"],
            bg=self.colors["bg"],
            activebackground=self.colors["card_hover"],
            activeforeground=self.colors["danger"],
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.delete_task
        )
        del_task_btn.pack(side=tk.LEFT)

        # Initial UI sync
        self.update_mode_ui(self.engine.current_mode)

    def start_timer_loop(self):
        """Called every second to tick the engine."""
        self.engine.tick()
        self._timer_job = self.root.after(1000, self.start_timer_loop)

    def on_engine_tick(self, time_left: int, progress: float):
        self.time_label.config(text=self.engine.get_formatted_time())
        self.update_progress_bar(progress)
        
        # Update window title with countdown
        mode_name = self.engine.current_mode.display_name
        self.root.title(f"({self.engine.get_formatted_time()}) {mode_name} - Modern Pomodoro")

    def on_engine_state_change(self, state: TimerState):
        if state == TimerState.RUNNING:
            self.start_btn.config(text="⏸ Durdur", bg=self.colors["danger"])
        else:
            self.start_btn.config(text="▶ Başlat", bg=get_accent_color(self.engine.current_mode, self.colors))

    def on_engine_mode_change(self, mode: TimerMode):
        self.update_mode_ui(mode)

    def on_engine_session_complete(self, prev_mode: TimerMode, next_mode: TimerMode):
        # Play sound notification if available
        if winsound:
            try:
                winsound.Beep(800, 300)
                winsound.Beep(1000, 400)
            except Exception:
                pass

        completed_count = self.engine.completed_pomodoros
        cycle_curr = self.engine.cycle_index
        cycle_total = self.engine.long_break_interval
        self.stats_label.config(text=f"Tamamlanan Pomodoro: {completed_count} | Döngü: {cycle_curr}/{cycle_total}")

        msg = f"{prev_mode.display_name} tamamlandı!"
        if next_mode == TimerMode.WORK:
            msg += "\nÇalışma zamanı başlasın!"
        else:
            msg += "\nDinlenme zamanı, harika iş çıkardın!"
        messagebox.showinfo("Pomodoro Oturumu", msg)

    def update_mode_ui(self, mode: TimerMode):
        accent = get_accent_color(mode, self.colors)
        self.status_label.config(text=mode.display_name, fg=accent)
        self.start_btn.config(bg=accent)

        # Highlight active mode button
        for m, btn in self.mode_buttons.items():
            if m == mode:
                btn.config(bg=self.colors["card_hover"], fg=self.colors["text_primary"])
            else:
                btn.config(bg=self.colors["card"], fg=self.colors["text_secondary"])

        completed_count = self.engine.completed_pomodoros
        cycle_curr = self.engine.cycle_index
        cycle_total = self.engine.long_break_interval
        self.stats_label.config(text=f"Tamamlanan Pomodoro: {completed_count} | Döngü: {cycle_curr}/{cycle_total}")

    def switch_mode_explicit(self, mode: TimerMode):
        if self.engine.state == TimerState.RUNNING:
            if not messagebox.askyesno("Oturumu Değiştir", "Çalışan bir oturum var. Modu değiştirmek istediğinize emin misiniz?"):
                return
        self.engine.switch_mode(mode, keep_running=False)

    def update_progress_bar(self, progress: float):
        self.progress_canvas.delete("progress")
        width = self.progress_canvas.winfo_width()
        if width < 10:
            width = 460  # fallback width
        fill_width = int(width * progress)
        accent = get_accent_color(self.engine.current_mode, self.colors)
        self.progress_canvas.create_rectangle(
            0, 0, fill_width, 6,
            fill=accent, outline="", tags="progress"
        )

    def add_task(self):
        text = self.task_entry.get().strip()
        if text:
            self.tasks_listbox.insert(tk.END, f"⏳ {text}")
            self.task_entry.delete(0, tk.END)

    def toggle_task(self):
        try:
            selection = self.tasks_listbox.curselection()
            if not selection:
                return
            idx = selection[0]
            item = self.tasks_listbox.get(idx)
            if item.startswith("⏳"):
                new_item = "✅ " + item[2:].strip()
                self.tasks_listbox.delete(idx)
                self.tasks_listbox.insert(idx, new_item)
                self.tasks_listbox.itemconfig(idx, fg=self.colors["text_secondary"])
            else:
                new_item = "⏳ " + item[2:].strip()
                self.tasks_listbox.delete(idx)
                self.tasks_listbox.insert(idx, new_item)
                self.tasks_listbox.itemconfig(idx, fg=self.colors["text_primary"])
        except Exception:
            pass

    def delete_task(self):
        try:
            selection = self.tasks_listbox.curselection()
            if selection:
                self.tasks_listbox.delete(selection[0])
        except Exception:
            pass

    def open_settings_window(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Zamanlayıcı Ayarları")
        settings_win.geometry("360x380")
        settings_win.config(bg=self.colors["bg"])
        settings_win.transient(self.root)
        settings_win.grab_set()

        tk.Label(
            settings_win,
            text="Süre Ayarları (Dakika)",
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg"]
        ).pack(pady=(20, 16))

        form_frame = tk.Frame(settings_win, bg=self.colors["bg"])
        form_frame.pack(fill=tk.X, padx=24)

        # Work minutes
        tk.Label(form_frame, text="Odaklanma Süresi:", fg=self.colors["text_secondary"], bg=self.colors["bg"], font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=8)
        work_spin = ttk.Spinbox(form_frame, from_=1, to=120, width=8)
        work_spin.set(self.engine.work_duration // 60)
        work_spin.grid(row=0, column=1, sticky="e", pady=8)

        # Short break
        tk.Label(form_frame, text="Kısa Mola Süresi:", fg=self.colors["text_secondary"], bg=self.colors["bg"], font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=8)
        short_spin = ttk.Spinbox(form_frame, from_=1, to=60, width=8)
        short_spin.set(self.engine.short_break_duration // 60)
        short_spin.grid(row=1, column=1, sticky="e", pady=8)

        # Long break
        tk.Label(form_frame, text="Uzun Mola Süresi:", fg=self.colors["text_secondary"], bg=self.colors["bg"], font=("Segoe UI", 10)).grid(row=2, column=0, sticky="w", pady=8)
        long_spin = ttk.Spinbox(form_frame, from_=1, to=60, width=8)
        long_spin.set(self.engine.long_break_duration // 60)
        long_spin.grid(row=2, column=1, sticky="e", pady=8)

        # Long break interval
        tk.Label(form_frame, text="Uzun Mola Aralığı:", fg=self.colors["text_secondary"], bg=self.colors["bg"], font=("Segoe UI", 10)).grid(row=3, column=0, sticky="w", pady=8)
        interval_spin = ttk.Spinbox(form_frame, from_=1, to=10, width=8)
        interval_spin.set(self.engine.long_break_interval)
        interval_spin.grid(row=3, column=1, sticky="e", pady=8)

        def save_settings():
            try:
                w = int(work_spin.get())
                s = int(short_spin.get())
                l = int(long_spin.get())
                i = int(interval_spin.get())

                self.engine.set_durations(w, s, l, i)
                settings_win.destroy()
                messagebox.showinfo("Ayarlar", "Ayarlar başarıyla güncellendi!")
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli sayısal değerler girin.")

        save_btn = tk.Button(
            settings_win,
            text="Kaydet",
            font=("Segoe UI", 10, "bold"),
            fg="#ffffff",
            bg=self.colors["button_bg"],
            activebackground=self.colors["button_hover"],
            activeforeground="#ffffff",
            bd=0,
            padx=24,
            pady=8,
            cursor="hand2",
            command=save_settings
        )
        save_btn.pack(pady=24)


def get_accent_color(mode: TimerMode, colors: dict) -> str:
    if mode == TimerMode.WORK:
        return colors["accent_work"]
    elif mode == TimerMode.SHORT_BREAK:
        return colors["accent_break"]
    else:
        return colors["accent_long"]


def main():
    root = tk.Tk()
    app = ModernPomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

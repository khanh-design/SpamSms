"""
SpamSms GUI — Dark theme desktop app using CustomTkinter.
Entry point for the EXE build.
"""
import sys
import os
import datetime
import threading
import customtkinter as ctk
from tkinter import messagebox

# ── Ensure src/ is importable when bundled as EXE ────────────────────────────
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from gui_engine import GuiEngine

# ── Theme ─────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

SOURCES = [
    # Playwright-based (run sequentially)
    "LongChau", "BachHoaXanh", "TGDD", "DienmayXanh", "Pharmacity",
    # HTTP API (verified working)
    "ViettelPost", "TV360", "FPTShop",
]
ACCENT = "#3B82F6"
SUCCESS_CLR = "#22C55E"
FAIL_CLR = "#EF4444"
WARN_CLR = "#F59E0B"


class SpamApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("💥 Spam SMS Tool  v2.0")
        self.geometry("700x780")
        self.resizable(False, False)
        self.configure(fg_color="#0F172A")

        self.engine = GuiEngine()
        self._source_vars: dict[str, ctk.BooleanVar] = {}
        self._result_labels: dict[str, ctk.CTkLabel] = {}

        self._build_ui()

    # ── UI Build ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        pad = {"padx": 20, "pady": 8}

        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=0, height=70)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text="💥  SPAM SMS TOOL",
            font=ctk.CTkFont("Arial", 24, "bold"),
            text_color=ACCENT,
        ).pack(side="left", padx=24, pady=16)
        ctk.CTkLabel(
            header,
            text="VN Edition v2.0",
            font=ctk.CTkFont("Arial", 12),
            text_color="#64748B",
        ).pack(side="left", pady=20)

        # ── Config card ───────────────────────────────────────────────────────
        card1 = self._card(self, "⚙️  Cấu hình")

        self._phone_entry = self._labeled_entry(card1, "📱 Số điện thoại mục tiêu:", "0986445057")
        self._count_entry = self._labeled_entry(card1, "🔁 Số lần gửi mỗi nguồn:", "1")

        # Mode row
        mode_row = ctk.CTkFrame(card1, fg_color="transparent")
        mode_row.pack(fill="x", **pad)
        ctk.CTkLabel(mode_row, text="⏰ Chế độ chạy:", width=200, anchor="w",
                     font=ctk.CTkFont("Arial", 13)).pack(side="left")
        self._mode_var = ctk.StringVar(value="once")
        ctk.CTkRadioButton(mode_row, text="Chạy 1 lần", variable=self._mode_var,
                           value="once", command=self._on_mode_change).pack(side="left", padx=8)
        ctk.CTkRadioButton(mode_row, text="Lên lịch", variable=self._mode_var,
                           value="schedule", command=self._on_mode_change).pack(side="left", padx=8)

        # Schedule interval (hidden by default)
        self._sched_frame = ctk.CTkFrame(card1, fg_color="transparent")
        self._sched_frame.pack(fill="x", padx=20)
        ctk.CTkLabel(self._sched_frame, text="   ⏱ Lặp lại mỗi (phút):", width=200,
                     anchor="w", font=ctk.CTkFont("Arial", 13)).pack(side="left")
        self._interval_entry = ctk.CTkEntry(self._sched_frame, width=100,
                                            placeholder_text="5",
                                            font=ctk.CTkFont("Arial", 13))
        self._interval_entry.pack(side="left")
        self._sched_frame.pack_forget()  # hidden initially

        # ── Sources card ──────────────────────────────────────────────────────
        card2 = self._card(self, "📡  Chọn nguồn gửi")
        src_grid = ctk.CTkFrame(card2, fg_color="transparent")
        src_grid.pack(fill="x", padx=20, pady=8)
        for i, src in enumerate(SOURCES):
            var = ctk.BooleanVar(value=True)
            self._source_vars[src] = var
            cb = ctk.CTkCheckBox(src_grid, text=src, variable=var,
                                 font=ctk.CTkFont("Arial", 13),
                                 checkmark_color="white", fg_color=ACCENT)
            cb.grid(row=i // 3, column=i % 3, sticky="w", padx=12, pady=6)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=12)
        self._start_btn = ctk.CTkButton(
            btn_row, text="🚀  BẮT ĐẦU", width=300, height=48,
            font=ctk.CTkFont("Arial", 16, "bold"),
            fg_color=ACCENT, hover_color="#2563EB",
            command=self._on_start,
        )
        self._start_btn.pack(side="left", padx=(0, 12))
        self._stop_btn = ctk.CTkButton(
            btn_row, text="⏹  DỪNG", width=140, height=48,
            font=ctk.CTkFont("Arial", 14, "bold"),
            fg_color="#374151", hover_color="#4B5563",
            state="disabled",
            command=self._on_stop,
        )
        self._stop_btn.pack(side="left")

        # ── Results card ──────────────────────────────────────────────────────
        card3 = self._card(self, "📊  Kết quả")
        self._total_label = ctk.CTkLabel(
            card3, text="Chưa chạy",
            font=ctk.CTkFont("Arial", 15, "bold"),
            text_color="#94A3B8",
        )
        self._total_label.pack(anchor="w", padx=20, pady=(4, 8))

        result_grid = ctk.CTkFrame(card3, fg_color="transparent")
        result_grid.pack(fill="x", padx=20, pady=(0, 8))
        for i, src in enumerate(SOURCES):
            ctk.CTkLabel(result_grid, text=f"{src}:", width=130, anchor="w",
                         font=ctk.CTkFont("Arial", 12)).grid(row=i // 2, column=(i % 2) * 2, sticky="w", padx=4, pady=2)
            lbl = ctk.CTkLabel(result_grid, text="—", width=80, anchor="w",
                               font=ctk.CTkFont("Arial", 12), text_color="#64748B")
            lbl.grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=4, pady=2)
            self._result_labels[src] = lbl

        # ── Log card ──────────────────────────────────────────────────────────
        card4 = self._card(self, "📝  Log")
        self._log_box = ctk.CTkTextbox(
            card4, height=160, font=ctk.CTkFont("Consolas", 12),
            fg_color="#0F172A", text_color="#CBD5E1",
            wrap="word",
        )
        self._log_box.pack(fill="x", padx=20, pady=(0, 12))
        self._log_box.configure(state="disabled")

        ctk.CTkButton(
            card4, text="🗑 Xóa log", width=100, height=28,
            font=ctk.CTkFont("Arial", 11),
            fg_color="#1E293B", hover_color="#334155",
            command=self._clear_log,
        ).pack(anchor="e", padx=20, pady=(0, 8))

    # ── UI Helpers ────────────────────────────────────────────────────────────

    def _card(self, parent, title: str) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="#1E293B", corner_radius=12)
        frame.pack(fill="x", padx=20, pady=6)
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont("Arial", 14, "bold"),
                     text_color="#CBD5E1").pack(anchor="w", padx=20, pady=(12, 4))
        ctk.CTkFrame(frame, fg_color="#334155", height=1).pack(fill="x", padx=20, pady=(0, 4))
        return frame

    def _labeled_entry(self, parent, label: str, placeholder: str) -> ctk.CTkEntry:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=6)
        ctk.CTkLabel(row, text=label, width=230, anchor="w",
                     font=ctk.CTkFont("Arial", 13)).pack(side="left")
        entry = ctk.CTkEntry(row, width=280, placeholder_text=placeholder,
                             font=ctk.CTkFont("Arial", 13))
        entry.pack(side="left")
        return entry

    def _on_mode_change(self):
        if self._mode_var.get() == "schedule":
            self._sched_frame.pack(fill="x", padx=20, pady=(0, 4))
        else:
            self._sched_frame.pack_forget()

    def _append_log(self, msg: str):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._log_box.configure(state="normal")
        self._log_box.insert("end", f"{ts}  {msg}\n")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _clear_log(self):
        self._log_box.configure(state="normal")
        self._log_box.delete("1.0", "end")
        self._log_box.configure(state="disabled")

    # ── Button handlers ───────────────────────────────────────────────────────

    def _on_start(self):
        phone = self._phone_entry.get().strip()
        if not phone or not phone.startswith("0"):
            messagebox.showerror("Lỗi", "Vui lòng nhập số điện thoại hợp lệ (bắt đầu bằng 0)")
            return

        try:
            count = int(self._count_entry.get().strip() or "1")
            count = max(1, min(100, count))
        except ValueError:
            count = 1

        sources = [s for s, v in self._source_vars.items() if v.get()]
        if not sources:
            messagebox.showerror("Lỗi", "Vui lòng chọn ít nhất 1 nguồn!")
            return

        interval = 0
        if self._mode_var.get() == "schedule":
            try:
                interval = int(self._interval_entry.get().strip() or "5")
                interval = max(1, interval)
            except ValueError:
                interval = 5

        # Reset results
        for lbl in self._result_labels.values():
            lbl.configure(text="—", text_color="#64748B")
        self._total_label.configure(text="🔄 Đang chạy...", text_color=WARN_CLR)

        self._start_btn.configure(state="disabled")
        self._stop_btn.configure(state="normal")
        self._append_log(f"🚀 Bắt đầu spam {phone} — {count} lần/nguồn × {len(sources)} nguồn")

        self.engine.start(
            phone=phone, count=count, sources=sources,
            on_log=lambda msg: self.after(0, self._append_log, msg),
            on_result=lambda src, ok: self.after(0, self._update_result, src, ok),
            on_done=lambda s, f: self.after(0, self._on_done, s, f),
            schedule_interval=interval,
        )

    def _on_stop(self):
        self.engine.stop()
        self._append_log("⏹ Đã yêu cầu dừng...")
        self._stop_btn.configure(state="disabled")
        self._start_btn.configure(state="normal")

    def _update_result(self, source: str, ok: bool):
        if source in self._result_labels:
            lbl = self._result_labels[source]
            if ok:
                lbl.configure(text="✅ OK", text_color=SUCCESS_CLR)
            else:
                lbl.configure(text="❌ Fail", text_color=FAIL_CLR)

    def _on_done(self, success: int, fail: int):
        total = success + fail
        if not self.engine.is_running():
            self._start_btn.configure(state="normal")
            self._stop_btn.configure(state="disabled")
        clr = SUCCESS_CLR if success > 0 else FAIL_CLR
        self._total_label.configure(
            text=f"✅ {success}/{total} thành công  ❌ {fail} thất bại",
            text_color=clr,
        )
        self._append_log(f"📊 Xong: {success}/{total} thành công")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = SpamApp()
    app.mainloop()

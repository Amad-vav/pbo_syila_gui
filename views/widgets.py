"""
views/widgets.py
Reusable components:
  - MetricCard: Stat card
  - SectionTitle: Section headers
  - NumberSpinbox: Custom number input with - and + buttons
  - apply_treeview_style: Styling helper for ttk.Treeview
"""
import customtkinter as ctk
from views.theme import *

class MetricCard(ctk.CTkFrame):
    def __init__(self, parent, title: str, value: str = "—",
                 accent_color: str = GOLD, icon: str = "", **kwargs):
        super().__init__(parent, fg_color=BG_CARD, corner_radius=RADIUS_LG,
                         border_width=1, border_color=BORDER_LIGHT, **kwargs)

        # Top accent bar
        ctk.CTkFrame(self, height=4, fg_color=accent_color, corner_radius=2
                     ).pack(fill="x", padx=0, pady=0)

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=12)
        inner.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(inner, text=f"{icon}  {title}" if icon else title,
                     font=ctk.CTkFont(size=FS_SMALL, weight="bold"),
                     text_color=TEXT_SUB, anchor="w"
                     ).grid(row=0, column=0, sticky="w")

        self._val_lbl = ctk.CTkLabel(
            inner, text=value,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT_DARK
        )
        self._val_lbl.grid(row=1, column=0, sticky="w", pady=(4, 0))

    def set_value(self, value: str):
        self._val_lbl.configure(text=value)


def section_title(parent, text: str, subtitle: str = "") -> ctk.CTkFrame:
    f = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(f, text=text,
                 font=ctk.CTkFont(size=FS_TITLE, weight="bold"),
                 text_color=TEXT_DARK
                 ).pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(f, text=subtitle,
                     font=ctk.CTkFont(size=FS_BODY),
                     text_color=TEXT_SUB
                     ).pack(anchor="w", pady=(2, 0))
    return f


class NumberSpinbox(ctk.CTkFrame):
    def __init__(self, parent, min_value: int = 1, max_value: int = 999,
                 initial_value: int = 1, on_change=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.min_value = min_value
        self.max_value = max_value
        self.value = initial_value
        self.on_change = on_change

        self.btn_minus = ctk.CTkButton(
            self, text="-", width=28, height=28,
            fg_color=BG_INPUT, border_color=BORDER_MED, border_width=1,
            text_color=TEXT_DARK, hover_color=BG_HOVER,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._minus
        )
        self.btn_minus.pack(side="left")

        self.entry = ctk.CTkEntry(
            self, width=45, height=28,
            fg_color=BG_CARD, border_color=BORDER_MED, border_width=1,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            justify="center"
        )
        self.entry.insert(0, str(self.value))
        self.entry.configure(state="readonly")
        self.entry.pack(side="left", padx=4)

        self.btn_plus = ctk.CTkButton(
            self, text="+", width=28, height=28,
            fg_color=BG_INPUT, border_color=BORDER_MED, border_width=1,
            text_color=TEXT_DARK, hover_color=BG_HOVER,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._plus
        )
        self.btn_plus.pack(side="left")

    def _minus(self):
        if self.value > self.min_value:
            self.value -= 1
            self._update_entry()
            if self.on_change:
                self.on_change(self.value)

    def _plus(self):
        if self.value < self.max_value:
            self.value += 1
            self._update_entry()
            if self.on_change:
                self.on_change(self.value)

    def _update_entry(self):
        self.entry.configure(state="normal")
        self.entry.delete(0, "end")
        self.entry.insert(0, str(self.value))
        self.entry.configure(state="readonly")

    def get(self) -> int:
        return self.value

    def set(self, val: int):
        self.value = max(self.min_value, min(self.max_value, val))
        self._update_entry()


def apply_treeview_style(style_name: str):
    from tkinter import ttk
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure(f"{style_name}.Treeview",
                    background=BG_CARD,
                    fieldbackground=BG_CARD,
                    foreground=TEXT_DARK,
                    rowheight=32,
                    borderwidth=0,
                    font=("Segoe UI", 10))
    style.configure(f"{style_name}.Treeview.Heading",
                    background=BG_SIDEBAR,
                    foreground=TEXT_SIDEBAR,
                    font=("Segoe UI", 10, "bold"),
                    borderwidth=0,
                    relief="flat")
    style.map(f"{style_name}.Treeview",
              background=[("selected", GREEN)],
              foreground=[("selected", TEXT_ACTIVE)])
    return style



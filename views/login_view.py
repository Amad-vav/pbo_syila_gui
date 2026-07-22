import customtkinter as ctk
from views.theme import *

class LoginView(ctk.CTkFrame):
    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color=BG_PRIMARY)
        self.on_login_success = on_login_success
        
        # Grid weight
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self._build_login_card()
        
    def _build_login_card(self):
        # Card container
        self.card = ctk.CTkFrame(
            self, width=420, height=500,
            fg_color=BG_CARD, corner_radius=RADIUS_LG,
            border_width=1, border_color=BORDER_LIGHT
        )
        self.card.grid(row=0, column=0, padx=20, pady=20)
        self.card.grid_propagate(False)
        self.card.grid_columnconfigure(0, weight=1)
        
        # Top color accent bar
        accent = ctk.CTkFrame(self.card, height=6, fg_color=GOLD, corner_radius=3)
        accent.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        
        # Logo / Brand
        logo_lbl = ctk.CTkLabel(
            self.card, text="🍒 Syila Buah",
            font=ctk.CTkFont(family="Outfit", size=30, weight="bold"),
            text_color=GOLD
        )
        logo_lbl.grid(row=1, column=0, pady=(45, 5))
        
        subtitle_lbl = ctk.CTkLabel(
            self.card, text="Aplikasi Kasir (Point of Sale)",
            font=ctk.CTkFont(size=FS_SUBTITLE),
            text_color=TEXT_SUB
        )
        subtitle_lbl.grid(row=2, column=0, pady=(0, 30))
        
        # Email Input
        email_lbl = ctk.CTkLabel(
            self.card, text="Email Kasir",
            font=ctk.CTkFont(size=FS_LABEL, weight="bold"),
            text_color=TEXT_MED, anchor="w"
        )
        email_lbl.grid(row=3, column=0, padx=40, sticky="w", pady=(10, 2))
        
        self.email_entry = ctk.CTkEntry(
            self.card, placeholder_text="e.g. kasir@syila.com",
            height=42, fg_color=BG_INPUT, border_color=BORDER_MED,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY),
            corner_radius=RADIUS_MD
        )
        self.email_entry.grid(row=4, column=0, padx=40, sticky="ew")
        
        # Password Input
        pass_lbl = ctk.CTkLabel(
            self.card, text="Password",
            font=ctk.CTkFont(size=FS_LABEL, weight="bold"),
            text_color=TEXT_MED, anchor="w"
        )
        pass_lbl.grid(row=5, column=0, padx=40, sticky="w", pady=(15, 2))
        
        # Password Input Frame to hold entry + eye button
        pass_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        pass_frame.grid(row=6, column=0, padx=40, sticky="ew")
        pass_frame.grid_columnconfigure(0, weight=1)
        
        self.pass_entry = ctk.CTkEntry(
            pass_frame, placeholder_text="●●●●●●●●", show="●",
            height=42, fg_color=BG_INPUT, border_color=BORDER_MED,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY),
            corner_radius=RADIUS_MD
        )
        self.pass_entry.grid(row=0, column=0, sticky="ew")
        self.pass_entry.bind("<Return>", lambda e: self._handle_login())
        
        def toggle_pass():
            if self.pass_entry.cget("show") == "●":
                self.pass_entry.configure(show="")
                btn_eye.configure(text="🔒")
            else:
                self.pass_entry.configure(show="●")
                btn_eye.configure(text="👁")
                
        btn_eye = ctk.CTkButton(
            pass_frame, text="👁", width=36, height=42,
            fg_color="transparent", hover_color=BG_INPUT,
            text_color=TEXT_MED, font=ctk.CTkFont(size=16),
            command=toggle_pass
        )
        btn_eye.grid(row=0, column=1, padx=(6, 0))
        
        # Error Label
        self.err_lbl = ctk.CTkLabel(
            self.card, text="",
            font=ctk.CTkFont(size=FS_SMALL, weight="bold"),
            text_color=RED, anchor="w"
        )
        self.err_lbl.grid(row=7, column=0, padx=40, sticky="w", pady=(8, 0))
        
        # Login Button
        self.btn_login = ctk.CTkButton(
            self.card, text="Masuk sebagai Kasir",
            height=46, fg_color=GREEN, hover_color=GREEN_DARK,
            text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD,
            command=self._handle_login
        )
        self.btn_login.grid(row=8, column=0, padx=40, pady=(20, 20), sticky="ew")
        
        # Help label
        help_lbl = ctk.CTkLabel(
            self.card, text="Default: kasir@syila.com / kasir123",
            font=ctk.CTkFont(size=FS_SMALL),
            text_color=TEXT_SUB
        )
        help_lbl.grid(row=9, column=0, pady=(0, 10))
        
    def _handle_login(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        if not email or not password:
            self.err_lbl.configure(text="Email dan password wajib diisi.")
            return
            
        self.btn_login.configure(state="disabled", text="Memverifikasi...")
        self.update()
        
        from models.pos_model import authenticate
        user = authenticate(email, password)
        
        self.btn_login.configure(state="normal", text="Masuk sebagai Kasir")
        
        if user:
            if user['role'] not in ('admin', 'kasir'):
                self.err_lbl.configure(text="Akses ditolak. Hanya Kasir & Admin.")
                return
            self.err_lbl.configure(text="")
            self.on_login_success(user)
        else:
            self.err_lbl.configure(text="Email atau password salah.")
            
    def clear(self):
        self.email_entry.delete(0, "end")
        self.pass_entry.delete(0, "end")
        self.err_lbl.configure(text="")

import customtkinter as ctk
from views.theme import *
from views.pos_view import PosView
from views.orders_view import OrdersView
from views.stock_view import StockView
from views.user_management_view import UserManagementView

class MainView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=BG_PRIMARY)
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=0) # Sidebar
        self.grid_columnconfigure(1, weight=1) # Main Content
        self.grid_rowconfigure(0, weight=1)
        
        self._build_sidebar()
        self._build_content_area()
        
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=240, fg_color=BG_SIDEBAR, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(4, weight=1) # spacer
        
        # Logo / Brand
        logo = ctk.CTkLabel(
            sidebar, text="🍒 Syila Buah",
            font=ctk.CTkFont(family="Outfit", size=22, weight="bold"),
            text_color=GOLD
        )
        logo.grid(row=0, column=0, padx=20, pady=(25, 5))
        
        tagline = ctk.CTkLabel(
            sidebar, text="KASIR SYSTEM v1.0",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=TEXT_GOLD
        )
        tagline.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        # User Profile info card
        profile_card = ctk.CTkFrame(sidebar, fg_color=BG_DARK_CARD, corner_radius=RADIUS_MD)
        profile_card.grid(row=2, column=0, padx=15, pady=(0, 20), sticky="ew")
        profile_card.grid_columnconfigure(0, weight=1)
        
        self.lbl_user_name = ctk.CTkLabel(
            profile_card, text="Username",
            font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            text_color=TEXT_ACTIVE
        )
        self.lbl_user_name.grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        
        lbl_role = ctk.CTkLabel(
            profile_card, text="🟢  Kasir Aktif",
            font=ctk.CTkFont(size=FS_SMALL),
            text_color=GREEN
        )
        lbl_role.grid(row=1, column=0, padx=12, pady=(0, 10), sticky="w")
        
        # Nav buttons
        self.nav_buttons = {}
        
        def create_nav_btn(text, row_idx, page_name):
            btn = ctk.CTkButton(
                sidebar, text=text, height=44,
                fg_color="transparent", text_color=TEXT_SIDEBAR,
                hover_color=BG_SIDEBAR_HOVER,
                font=ctk.CTkFont(size=FS_BODY, weight="bold"),
                anchor="w", corner_radius=RADIUS_SM,
                command=lambda: self.controller.switch_page(page_name)
            )
            btn.grid(row=row_idx, column=0, padx=12, pady=3, sticky="ew")
            self.nav_buttons[page_name] = btn
            
        create_nav_btn("  🛒   POS Transaksi", 3, "pos")
        create_nav_btn("  📊   Laporan Toko", 4, "orders")
        create_nav_btn("  📦   Stok Buah", 5, "stock")
        create_nav_btn("  👥   Kelola User & Member", 6, "user_management")
        
        # Logout button
        btn_logout = ctk.CTkButton(
            sidebar, text="  🚪   Keluar / Logout", height=44,
            fg_color="transparent", text_color=RED,
            hover_color="#3B1C1C",
            font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            anchor="w", corner_radius=RADIUS_SM,
            command=self.controller.logout
        )
        btn_logout.grid(row=7, column=0, padx=12, pady=(0, 20), sticky="ew")
        
    def _build_content_area(self):
        # Container frame for subviews
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Create pages
        self.pages = {
            "pos": PosView(self.content_frame, self.controller),
            "orders": OrdersView(self.content_frame, self.controller),
            "stock": StockView(self.content_frame, self.controller),
            "user_management": UserManagementView(self.content_frame, self.controller)
        }
        
    def set_user_details(self, user):
        self.lbl_user_name.configure(text=user['name'])
        
    def show_page(self, page_name):
        # Hide all pages
        for p in self.pages.values():
            p.grid_remove()
            
        # De-select all nav buttons
        for btn in self.nav_buttons.values():
            btn.configure(fg_color="transparent", text_color=TEXT_SIDEBAR)
            
        # Show selected page
        if page_name in self.pages:
            self.pages[page_name].grid(row=0, column=0, sticky="nsew")
            
            # Select nav button
            self.nav_buttons[page_name].configure(fg_color=GOLD, text_color="#1A1A00")
            
            # Load page data
            if page_name == "pos":
                self.pages["pos"].load_catalog()
            elif page_name == "orders":
                self.pages["orders"].load_orders()
                self.pages["orders"].load_stock_history()
                self.pages["orders"].load_member_report()
            elif page_name == "stock":
                self.pages["stock"].load_stocks()
            elif page_name == "user_management":
                self.pages["user_management"].load_cashiers()
                self.pages["user_management"].load_members()

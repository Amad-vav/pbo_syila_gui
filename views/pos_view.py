import customtkinter as ctk
from tkinter import messagebox
from views.theme import *
from views.widgets import section_title, NumberSpinbox
from models.pos_model import get_categories, get_active_products, get_customers, create_order, get_member_by_id
import datetime
import os
import tempfile

class ReceiptDialog(ctk.CTkToplevel):
    def __init__(self, parent, invoice_data):
        super().__init__(parent)
        self.invoice_data = invoice_data
        
        self.title(f"Struk Transaksi - {invoice_data['invoice_no']}")
        self.geometry("400x650")
        self.resizable(True, True)
        self.configure(fg_color=BG_CARD)
        self.grab_set()
        self.focus_force()
        self._center(400, 650)
        self._build()
        
    def _center(self, w, h):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        
    def _build(self):
        # Action buttons frame (at the bottom, fixed)
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(side="bottom", fill="x", padx=30, pady=10)
        
        ctk.CTkButton(action_frame, text="🖨️  Cetak Struk", height=38,
                      fg_color=GOLD, hover_color=GOLD_HOVER,
                      text_color="#1A1A00", font=ctk.CTkFont(size=FS_BODY, weight="bold"),
                      command=self.print_receipt).pack(fill="x", pady=(0, 6))
        
        ctk.CTkButton(action_frame, text="Selesai & Tutup", height=38,
                      fg_color=GREEN, hover_color=GREEN_DARK,
                      text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
                      command=self.destroy).pack(fill="x")

        # Scrollable area for the actual receipt content
        receipt_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        receipt_scroll.pack(side="top", fill="both", expand=True, padx=10, pady=10)

        # Header (Receipt style)
        ctk.CTkLabel(receipt_scroll, text="🍒 SYILA BUAH", 
                      font=ctk.CTkFont(family="Courier New", size=20, weight="bold"),
                      text_color=TEXT_DARK).pack(pady=(10, 2))
        ctk.CTkLabel(receipt_scroll, text="Bandung, Jawa Barat", 
                      font=ctk.CTkFont(family="Courier New", size=11),
                      text_color=TEXT_SUB).pack()
        ctk.CTkLabel(receipt_scroll, text="Telp: 0812-3456-7890", 
                      font=ctk.CTkFont(family="Courier New", size=11),
                      text_color=TEXT_SUB).pack()
        
        # Separator line
        ctk.CTkLabel(receipt_scroll, text="------------------------------------------", 
                      font=ctk.CTkFont(family="Courier New", size=12),
                      text_color=TEXT_MED).pack(pady=5)
                      
        # Metadata
        meta_frame = ctk.CTkFrame(receipt_scroll, fg_color="transparent")
        meta_frame.pack(fill="x", padx=20)
        
        def add_meta(left, right):
            f = ctk.CTkFrame(meta_frame, fg_color="transparent")
            f.pack(fill="x")
            ctk.CTkLabel(f, text=left, font=ctk.CTkFont(family="Courier New", size=11), text_color=TEXT_DARK).pack(side="left")
            ctk.CTkLabel(f, text=right, font=ctk.CTkFont(family="Courier New", size=11), text_color=TEXT_DARK).pack(side="right")
            
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        add_meta("No. Invoice:", self.invoice_data['invoice_no'])
        add_meta("Tanggal:", now_str)
        add_meta("Kasir:", self.invoice_data['cashier'])
        add_meta("Pelanggan:", self.invoice_data['customer'])
        
        ctk.CTkLabel(receipt_scroll, text="------------------------------------------", 
                      font=ctk.CTkFont(family="Courier New", size=12),
                      text_color=TEXT_MED).pack(pady=5)
                      
        # Items list (no nested scrollable frame to avoid double scrolls)
        items_frame = ctk.CTkFrame(receipt_scroll, fg_color="transparent")
        items_frame.pack(fill="x", padx=20)
        
        for item in self.invoice_data['items']:
            row = ctk.CTkFrame(items_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row, text=item['name'], font=ctk.CTkFont(family="Courier New", size=11, weight="bold"), text_color=TEXT_DARK).pack(side="left")
            
            detail_str = f"{item['qty']} {item['unit']} x Rp {item['price']:,.0f}"
            sub_str = f"Rp {item['qty']*item['price']:,.0f}"
            
            row2 = ctk.CTkFrame(items_frame, fg_color="transparent")
            row2.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(row2, text=f"  {detail_str}", font=ctk.CTkFont(family="Courier New", size=11), text_color=TEXT_MED).pack(side="left")
            ctk.CTkLabel(row2, text=sub_str, font=ctk.CTkFont(family="Courier New", size=11), text_color=TEXT_DARK).pack(side="right")
            
        ctk.CTkLabel(receipt_scroll, text="------------------------------------------", 
                      font=ctk.CTkFont(family="Courier New", size=12),
                      text_color=TEXT_MED).pack(pady=5)
                      
        # Summary calculations
        summary_frame = ctk.CTkFrame(receipt_scroll, fg_color="transparent")
        summary_frame.pack(fill="x", padx=20)
        
        def add_summary_line(left, right, bold=False):
            f = ctk.CTkFrame(summary_frame, fg_color="transparent")
            f.pack(fill="x")
            f_size = 12 if bold else 11
            f_weight = "bold" if bold else "normal"
            ctk.CTkLabel(f, text=left, font=ctk.CTkFont(family="Courier New", size=f_size, weight=f_weight), text_color=TEXT_DARK).pack(side="left")
            ctk.CTkLabel(f, text=right, font=ctk.CTkFont(family="Courier New", size=f_size, weight=f_weight), text_color=TEXT_DARK).pack(side="right")
            
        add_summary_line("Subtotal:", f"Rp {self.invoice_data['raw_subtotal']:,.0f}")
        if self.invoice_data.get('discount_amount', 0) > 0:
            add_summary_line(f"Diskon ({self.invoice_data.get('discount_percent', 0)}%):", f"-Rp {self.invoice_data['discount_amount']:,.0f}", bold=True)
        if self.invoice_data['shipping_cost'] > 0:
            add_summary_line("Ongkir (Diantar):", f"Rp {self.invoice_data['shipping_cost']:,.0f}")
        add_summary_line("TOTAL NET:", f"Rp {self.invoice_data['total']:,.0f}", bold=True)
        add_summary_line("Pembayaran:", self.invoice_data['payment_method'])
        
        if self.invoice_data['payment_method'] == "Tunai":
            add_summary_line("Bayar:", f"Rp {self.invoice_data['cash_received']:,.0f}")
            add_summary_line("Kembali:", f"Rp {self.invoice_data['change']:,.0f}", bold=True)
            
        if self.invoice_data.get('member_info'):
            ctk.CTkLabel(receipt_scroll, text=self.invoice_data['member_info'], 
                          font=ctk.CTkFont(family="Courier New", size=10),
                          text_color=TEXT_MED).pack(pady=5)
                          
        ctk.CTkLabel(receipt_scroll, text="==========================================", 
                      font=ctk.CTkFont(family="Courier New", size=12),
                      text_color=TEXT_MED).pack(pady=5)
                      
        ctk.CTkLabel(receipt_scroll, text="Terima Kasih Atas Kunjungan Anda!", 
                      font=ctk.CTkFont(family="Courier New", size=11, weight="bold"),
                      text_color=GREEN).pack(pady=(0, 15))

    def print_receipt(self):
        """Generate a text receipt and send to Windows default printer."""
        d = self.invoice_data
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        lines = [
            "=" * 42,
            "          SYILA BUAH",
            "       Bandung, Jawa Barat",
            "      Telp: 0812-3456-7890",
            "-" * 42,
            f"No. Invoice : {d['invoice_no']}",
            f"Tanggal     : {now_str}",
            f"Kasir       : {d['cashier']}",
            f"Pelanggan   : {d['customer']}",
            "-" * 42,
        ]
        for item in d['items']:
            lines.append(f"{item['name']}")
            lines.append(f"  {item['qty']} {item['unit']} x Rp {item['price']:,.0f}  =  Rp {item['qty']*item['price']:,.0f}")
        lines.append("-" * 42)
        lines.append(f"Subtotal    : Rp {d['raw_subtotal']:,.0f}")
        if d.get('discount_amount', 0) > 0:
            lines.append(f"Diskon ({d.get('discount_percent',0)}%) : -Rp {d['discount_amount']:,.0f}")
        if d['shipping_cost'] > 0:
            lines.append(f"Ongkir      : Rp {d['shipping_cost']:,.0f}")
        lines.append(f"TOTAL NET   : Rp {d['total']:,.0f}")
        lines.append(f"Bayar       : {d['payment_method']}")
        if d['payment_method'] == "Tunai":
            lines.append(f"Uang Diterima: Rp {d['cash_received']:,.0f}")
            lines.append(f"Kembalian   : Rp {d['change']:,.0f}")
        if d.get('member_info'):
            lines.append("-" * 42)
            lines += d['member_info'].split('\n')
        lines += [
            "=" * 42,
            "   Terima Kasih Atas Kunjungan Anda!",
            "",
        ]
        receipt_text = "\n".join(lines)
        
        try:
            # Write to a temp .txt file and open with Windows print verb
            tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
                                              encoding='utf-8', prefix='struk_syila_')
            tmp.write(receipt_text)
            tmp.close()
            os.startfile(tmp.name, "print")
            messagebox.showinfo("Cetak", "Struk telah dikirim ke printer.", parent=self)
        except Exception as e:
            # Fallback: just show the text in a new dialog
            fallback = ctk.CTkToplevel(self)
            fallback.title("Teks Struk")
            fallback.geometry("420x520")
            tb = ctk.CTkTextbox(fallback, font=ctk.CTkFont(family="Courier New", size=11))
            tb.pack(fill="both", expand=True, padx=10, pady=10)
            tb.insert("end", receipt_text)
            tb.configure(state="disabled")
            messagebox.showwarning("Info", f"Printer tidak tersedia. Teks struk ditampilkan.\nError: {e}", parent=self)

class PosView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # POS Cart: list of items e.g., {product_id: {name, price, qty, unit, max_stock}}
        self.cart = {}
        self.selected_member = None
        
        self.grid_columnconfigure(0, weight=3) # left catalog panel
        self.grid_columnconfigure(1, weight=2) # right cart panel
        self.grid_rowconfigure(0, weight=1)
        
        self._build_catalog_panel()
        self._build_cart_panel()
        
    def _build_catalog_panel(self):
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(2, weight=1)
        
        # Header with Search
        hdr = ctk.CTkFrame(left_panel, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        hdr.grid_columnconfigure(0, weight=1)
        
        section_title(hdr, "🛒 POS Penjualan Kasir", "Cari produk buah dan masukkan ke keranjang belanja pelanggan.").grid(row=0, column=0, sticky="w")
        
        search_f = ctk.CTkFrame(hdr, fg_color="transparent")
        search_f.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        search_f.grid_columnconfigure(0, weight=1)
        
        self.search_entry = ctk.CTkEntry(
            search_f, placeholder_text="Cari nama buah...", height=36,
            fg_color=BG_CARD, border_color=BORDER_LIGHT, text_color=TEXT_DARK
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_catalog())
        
        self.cat_combo = ctk.CTkComboBox(
            search_f, values=["Semua Kategori"], height=36, width=160,
            fg_color=BG_CARD, border_color=BORDER_LIGHT, text_color=TEXT_DARK,
            button_color=GOLD, command=lambda v: self.load_catalog()
        )
        self.cat_combo.set("Semua Kategori")
        self.cat_combo.grid(row=0, column=1, sticky="e")
        
        # Separator line
        ctk.CTkFrame(left_panel, height=1, fg_color=BORDER_LIGHT).grid(row=1, column=0, sticky="ew", pady=10)
        
        # Catalog scrollable grid
        self.catalog_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="transparent")
        self.catalog_scroll.grid(row=2, column=0, sticky="nsew")
        
        # Categories mapping
        self.categories_map = {"Semua Kategori": "Semua"}
        cats = get_categories()
        cat_values = ["Semua Kategori"]
        for cat in cats:
            cat_values.append(cat['name'])
            self.categories_map[cat['name']] = cat['id']
        self.cat_combo.configure(values=cat_values)
        
    def load_catalog(self):
        # Clear children
        for w in self.catalog_scroll.winfo_children():
            w.destroy()
            
        search_query = self.search_entry.get().strip()
        cat_name = self.cat_combo.get()
        cat_id = self.categories_map.get(cat_name, "Semua")
        
        products = get_active_products(search_query, cat_id)
        
        columns = 3
        self.catalog_scroll.grid_columnconfigure(list(range(columns)), weight=1)
        
        for idx, prod in enumerate(products):
            col = idx % columns
            row = idx // columns
            
            card = ctk.CTkFrame(self.catalog_scroll, fg_color=BG_CARD, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER_LIGHT)
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            
            emoji_ph = "🍎"
            if "apel" in prod['name'].lower(): emoji_ph = "🍎"
            elif "jeruk" in prod['name'].lower(): emoji_ph = "🍊"
            elif "mangga" in prod['name'].lower(): emoji_ph = "🥭"
            elif "pisang" in prod['name'].lower(): emoji_ph = "🍌"
            elif "alpukat" in prod['name'].lower(): emoji_ph = "🥑"
            elif "anggur" in prod['name'].lower(): emoji_ph = "🍇"
            elif "semangka" in prod['name'].lower(): emoji_ph = "🍉"
            elif "melon" in prod['name'].lower(): emoji_ph = "🍈"
            elif "pepaya" in prod['name'].lower(): emoji_ph = "🥭"
            elif "buah naga" in prod['name'].lower(): emoji_ph = "🐉"
            elif "nanas" in prod['name'].lower(): emoji_ph = "🍍"
            elif "stroberi" in prod['name'].lower(): emoji_ph = "🍓"
            
            lbl_emoji = ctk.CTkLabel(card, text=emoji_ph, font=ctk.CTkFont(size=36))
            lbl_emoji.grid(row=0, column=0, pady=(15, 5))
            
            lbl_name = ctk.CTkLabel(card, text=prod['name'], font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK, anchor="center")
            lbl_name.grid(row=1, column=0, padx=8, pady=(2, 0))
            
            lbl_cat = ctk.CTkLabel(card, text=prod['category_name'], font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_SUB, anchor="center")
            lbl_cat.grid(row=2, column=0, padx=8, pady=0)
            
            lbl_price = ctk.CTkLabel(card, text=f"Rp {prod['price']:,.0f} / {prod['unit']}", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=GOLD_TEXT)
            lbl_price.grid(row=3, column=0, pady=(5, 2))
            
            stock_color = GREEN if prod['stock'] > 15 else RED
            lbl_stock = ctk.CTkLabel(card, text=f"Stok: {prod['stock']} {prod['unit']}", font=ctk.CTkFont(size=FS_SMALL, weight="bold"), text_color=stock_color)
            lbl_stock.grid(row=4, column=0, pady=(0, 10))
            
            if prod['stock'] > 0:
                btn_add = ctk.CTkButton(
                    card, text="Tambah ke Cart", height=32,
                    fg_color=GREEN, hover_color=GREEN_DARK,
                    text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_SMALL, weight="bold"),
                    command=lambda p=prod: self.add_to_cart(p)
                )
            else:
                btn_add = ctk.CTkButton(
                    card, text="Stok Habis", height=32,
                    fg_color=GRAY, state="disabled",
                    text_color=TEXT_LIGHT, font=ctk.CTkFont(size=FS_SMALL, weight="bold")
                )
            btn_add.grid(row=5, column=0, padx=12, pady=(0, 14), sticky="ew")
            
    def _build_cart_panel(self):
        self.right_panel = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER_LIGHT)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(4, 0), pady=0)
        self.right_panel.grid_columnconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(self.right_panel, text="🛒 Keranjang Belanja Kasir",
                     font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"),
                     text_color=TEXT_DARK).grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")
                     
        self.cart_scroll = ctk.CTkScrollableFrame(self.right_panel, fg_color="transparent")
        self.cart_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        # Billing details container
        billing_frame = ctk.CTkScrollableFrame(self.right_panel, fg_color=BG_PRIMARY, height=270)
        billing_frame.grid(row=2, column=0, sticky="ew", padx=14, pady=(5, 14))
        billing_frame.grid_columnconfigure(1, weight=1)
        
        # 1. Tipe Pelanggan Combo
        ctk.CTkLabel(billing_frame, text="Tipe Pelanggan:",
                     font=ctk.CTkFont(size=FS_LABEL, weight="bold"), text_color=TEXT_MED
                    ).grid(row=0, column=0, padx=12, pady=6, sticky="w")
        self.tier_combo = ctk.CTkComboBox(
            billing_frame, values=["Biasa (diskon 2% per 100rb)", "Member"], height=32,
            fg_color=BG_CARD, border_color=BORDER_MED, button_color=GOLD,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY), state="readonly",
            command=lambda v: self.on_tier_changed()
        )
        self.tier_combo.set("Biasa (diskon 2% per 100rb)")
        self.tier_combo.grid(row=0, column=1, padx=(0, 12), pady=6, sticky="ew")
        
        # 2. Member Search Area (Hidden by default)
        self.member_search_frame = ctk.CTkFrame(billing_frame, fg_color="transparent")
        
        self.member_id_entry = ctk.CTkEntry(
            self.member_search_frame, placeholder_text="ID/Phone Member...", height=30,
            fg_color=BG_CARD, border_color=BORDER_MED, text_color=TEXT_DARK, width=120
        )
        self.member_id_entry.pack(side="left", fill="x", expand=True)
        
        btn_find_member = ctk.CTkButton(
            self.member_search_frame, text="Cari", width=50, height=30,
            fg_color=GOLD, hover_color=GOLD_HOVER, text_color="#1A1A00",
            font=ctk.CTkFont(size=FS_SMALL, weight="bold"), command=self.search_member
        )
        btn_find_member.pack(side="right", padx=(5, 0))
        
        self.lbl_member_info = ctk.CTkLabel(billing_frame, text="", font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_MED, justify="left")
        
        # Customer selector removed (Walk-in is default, no need to select)
        # Keep a hidden cust_combo for backward compatibility in process_checkout
        self.cust_combo = ctk.CTkComboBox(
            billing_frame, values=["Pelanggan Umum (Walk-in)"], height=32,
            fg_color=BG_CARD, border_color=BORDER_MED, button_color=GOLD,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY), state="readonly"
        )
        self.cust_combo.set("Pelanggan Umum (Walk-in)")
        # intentionally NOT gridded — hidden
        
        self.customers_map = {"Pelanggan Umum (Walk-in)": 0}
        custs = get_customers()
        for cust in custs:
            if cust['name'] == 'Pelanggan Umum':
                self.customers_map["Pelanggan Umum (Walk-in)"] = cust['id']
            self.customers_map[cust['name']] = cust['id']
        
        # 3. Shipping method
        ctk.CTkLabel(billing_frame, text="Metode Kirim:", font=ctk.CTkFont(size=FS_LABEL, weight="bold"), text_color=TEXT_MED).grid(row=4, column=0, padx=12, pady=6, sticky="w")
        self.ship_combo = ctk.CTkComboBox(
            billing_frame, values=["Ambil di Tempat", "Diantar (Ongkir 15rb)"], height=32,
            fg_color=BG_CARD, border_color=BORDER_MED, button_color=GOLD,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY), state="readonly",
            command=lambda v: self.recalculate_totals()
        )
        self.ship_combo.set("Ambil di Tempat")
        self.ship_combo.grid(row=4, column=1, padx=(0, 12), pady=6, sticky="ew")
        
        # Separator
        sep = ctk.CTkFrame(billing_frame, height=1, fg_color=BORDER_MED)
        sep.grid(row=5, column=0, columnspan=2, sticky="ew", padx=12, pady=8)
        
        # Totals
        lbl_sub = ctk.CTkLabel(billing_frame, text="Subtotal:", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_MED)
        lbl_sub.grid(row=6, column=0, padx=12, pady=2, sticky="w")
        self.lbl_sub_val = ctk.CTkLabel(billing_frame, text="Rp 0", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK)
        self.lbl_sub_val.grid(row=6, column=1, padx=12, pady=2, sticky="e")
        
        lbl_discount = ctk.CTkLabel(billing_frame, text="Diskon:", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_MED)
        lbl_discount.grid(row=7, column=0, padx=12, pady=2, sticky="w")
        self.lbl_discount_val = ctk.CTkLabel(billing_frame, text="Rp 0 (0%)", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK)
        self.lbl_discount_val.grid(row=7, column=1, padx=12, pady=2, sticky="e")
        
        self.lbl_points_info = ctk.CTkLabel(billing_frame, text="", font=ctk.CTkFont(size=FS_SMALL), text_color=GOLD_TEXT)
        self.lbl_points_info.grid(row=8, column=0, columnspan=2, padx=12, pady=2, sticky="w")
        self.lbl_points_info.grid_remove()
        
        lbl_ongkir = ctk.CTkLabel(billing_frame, text="Biaya Kirim:", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_MED)
        lbl_ongkir.grid(row=9, column=0, padx=12, pady=2, sticky="w")
        self.lbl_ongkir_val = ctk.CTkLabel(billing_frame, text="Rp 0", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_DARK)
        self.lbl_ongkir_val.grid(row=9, column=1, padx=12, pady=2, sticky="e")
        
        lbl_total = ctk.CTkLabel(billing_frame, text="TOTAL BELANJA:", font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"), text_color=TEXT_DARK)
        lbl_total.grid(row=10, column=0, padx=12, pady=4, sticky="w")
        self.lbl_total_val = ctk.CTkLabel(billing_frame, text="Rp 0", font=ctk.CTkFont(size=FS_TITLE, weight="bold"), text_color=GREEN)
        self.lbl_total_val.grid(row=10, column=1, padx=12, pady=4, sticky="e")
        
        # Payment Method
        ctk.CTkLabel(billing_frame, text="Bayar Dengan:", font=ctk.CTkFont(size=FS_LABEL, weight="bold"), text_color=TEXT_MED).grid(row=11, column=0, padx=12, pady=6, sticky="w")
        self.pay_combo = ctk.CTkComboBox(
            billing_frame, values=["Tunai", "QRIS", "Transfer Bank"], height=32,
            fg_color=BG_CARD, border_color=BORDER_MED, button_color=GOLD,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY), state="readonly",
            command=lambda v: self._toggle_cash_received_visibility()
        )
        self.pay_combo.set("Tunai")
        self.pay_combo.grid(row=11, column=1, padx=(0, 12), pady=6, sticky="ew")
        
        # Cash input (show only if Tunai)
        self.cash_label = ctk.CTkLabel(billing_frame, text="Uang Tunai:", font=ctk.CTkFont(size=FS_LABEL, weight="bold"), text_color=TEXT_MED)
        self.cash_label.grid(row=12, column=0, padx=12, pady=6, sticky="w")
        self.cash_entry = ctk.CTkEntry(
            billing_frame, placeholder_text="e.g. 50000", height=32,
            fg_color=BG_CARD, border_color=BORDER_MED, text_color=TEXT_DARK,
            font=ctk.CTkFont(size=FS_BODY, weight="bold")
        )
        self.cash_entry.grid(row=12, column=1, padx=(0, 12), pady=6, sticky="ew")
        self.cash_entry.bind("<KeyRelease>", lambda e: self.calculate_change())
        
        # Change (Kembalian)
        self.change_label = ctk.CTkLabel(billing_frame, text="Kembalian:", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_MED)
        self.change_label.grid(row=13, column=0, padx=12, pady=4, sticky="w")
        self.lbl_change_val = ctk.CTkLabel(billing_frame, text="Rp 0", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK)
        self.lbl_change_val.grid(row=13, column=1, padx=12, pady=4, sticky="e")
        
        # Checkout Button
        self.btn_pay = ctk.CTkButton(
            self.right_panel, text="Proses Transaksi", height=46,
            fg_color=GREEN, hover_color=GREEN_DARK,
            text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"),
            corner_radius=RADIUS_MD, command=self.process_checkout
        )
        self.btn_pay.grid(row=3, column=0, padx=14, pady=(0, 16), sticky="ew")

    def on_tier_changed(self):
        tier = self.tier_combo.get()
        if tier == "Member":
            self.member_search_frame.grid(row=1, column=0, columnspan=2, padx=12, pady=6, sticky="ew")
            self.lbl_member_info.grid(row=2, column=0, columnspan=2, padx=12, pady=2, sticky="w")
        else:
            self.member_search_frame.grid_remove()
            self.lbl_member_info.grid_remove()
            self.lbl_member_info.configure(text="")
            self.selected_member = None
            
        self.recalculate_totals()
        
    def search_member(self):
        mid = self.member_id_entry.get().strip()
        if not mid:
            messagebox.showerror("Error", "Masukkan ID/No HP Member.", parent=self)
            return
            
        member = get_member_by_id(mid)
        if member:
            self.selected_member = member
            status_text = member['status'].upper()
            if member['status'] == 'tidak aktif':
                status_text += " (MATI - >2 bln tidak belanja)"
                self.lbl_member_info.configure(text=f"Nama: {member['name']}\nStatus: {status_text}\n(Poin & Diskon tidak aktif)", text_color=RED)
            else:
                self.lbl_member_info.configure(text=f"Nama: {member['name']}\nPoin: {member['member_points']} | Status: {status_text}", text_color=GREEN)
        else:
            self.selected_member = None
            self.lbl_member_info.configure(text="Member tidak ditemukan!", text_color=RED)
            
        self.recalculate_totals()

    def _toggle_cash_received_visibility(self):
        method = self.pay_combo.get()
        if method == "Tunai":
            self.cash_label.grid()
            self.cash_entry.grid()
            self.change_label.grid()
            self.lbl_change_val.grid()
        else:
            self.cash_label.grid_remove()
            self.cash_entry.grid_remove()
            self.change_label.grid_remove()
            self.lbl_change_val.grid_remove()
            
    def add_to_cart(self, product):
        prod_id = product['id']
        if prod_id in self.cart:
            if self.cart[prod_id]['qty'] < product['stock']:
                self.cart[prod_id]['qty'] += 1
            else:
                messagebox.showwarning("Stok Terbatas", f"Stok maksimum untuk {product['name']} adalah {product['stock']} {product['unit']}.", parent=self)
                return
        else:
            self.cart[prod_id] = {
                'id': prod_id,
                'name': product['name'],
                'price': float(product['price']),
                'qty': 1,
                'unit': product['unit'],
                'max_stock': product['stock']
            }
        self.rebuild_cart_widgets()
        self.recalculate_totals()
        
    def update_cart_item_qty(self, prod_id, new_qty):
        if prod_id in self.cart:
            self.cart[prod_id]['qty'] = new_qty
            self.recalculate_totals()
            
    def remove_cart_item(self, prod_id):
        if prod_id in self.cart:
            del self.cart[prod_id]
            self.rebuild_cart_widgets()
            self.recalculate_totals()
            
    def rebuild_cart_widgets(self):
        for w in self.cart_scroll.winfo_children():
            w.destroy()
            
        for prod_id, item in self.cart.items():
            row = ctk.CTkFrame(self.cart_scroll, fg_color=BG_PRIMARY, corner_radius=RADIUS_SM, border_width=1, border_color=BORDER_LIGHT)
            row.pack(fill="x", pady=3)
            row.grid_columnconfigure(0, weight=1)
            row.grid_rowconfigure(0, weight=1)
            
            details_f = ctk.CTkFrame(row, fg_color="transparent")
            details_f.grid(row=0, column=0, padx=10, pady=8, sticky="w")
            
            ctk.CTkLabel(details_f, text=item['name'], font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w")
            ctk.CTkLabel(details_f, text=f"Rp {item['price']:,.0f}/{item['unit']}", font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_SUB).pack(anchor="w")
            
            ctrl_f = ctk.CTkFrame(row, fg_color="transparent")
            ctrl_f.grid(row=0, column=1, padx=10, pady=8, sticky="e")
            
            spinbox = NumberSpinbox(ctrl_f, min_value=1, max_value=item['max_stock'], initial_value=item['qty'],
                                    on_change=lambda val, p=prod_id: self.update_cart_item_qty(p, val))
            spinbox.pack(side="left")
            
            btn_del = ctk.CTkButton(
                ctrl_f, text="🗑", width=32, height=28, fg_color=RED_BG, hover_color=RED_BORDER,
                text_color=RED, font=ctk.CTkFont(size=14), corner_radius=RADIUS_SM,
                command=lambda p=prod_id: self.remove_cart_item(p)
            )
            btn_del.pack(side="left", padx=(6, 0))

    def recalculate_totals(self):
        subtotal = sum(item['qty'] * item['price'] for item in self.cart.values())
        ship_method = self.ship_combo.get()
        ongkir = 15000 if "Diantar" in ship_method else 0
        
        tier = self.tier_combo.get()
        discount_percent = 0
        points_used = 0
        points_earned = 0
        
        # Biasa: 2% per kelipatan Rp 100.000
        if "Biasa" in tier:
            discount_percent = int(subtotal // 100000) * 2
        elif tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
            points = self.selected_member['member_points']
            # 1% per 2 poin (setiap 2 poin = 1% diskon)
            usable_pairs = points // 2
            discount_percent = usable_pairs          # 1% per pair
            points_used = usable_pairs * 2           # poin yg dipakai
            
        if discount_percent > 100:
            discount_percent = 100
            
        discount_amount = (subtotal * discount_percent) / 100
        net_subtotal = subtotal - discount_amount
        total = net_subtotal + ongkir
        
        if tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
            points_earned = int(net_subtotal // 20000)
            sisa_poin = (self.selected_member['member_points'] - points_used) + points_earned
            self.lbl_points_info.configure(
                text=f"Poin Terpakai: {points_used} | Poin Baru: +{points_earned} | Sisa Setelah: {sisa_poin} poin"
            )
            self.lbl_points_info.grid()
        else:
            self.lbl_points_info.grid_remove()
            
        self.lbl_sub_val.configure(text=f"Rp {subtotal:,.0f}")
        self.lbl_discount_val.configure(text=f"Rp {discount_amount:,.0f} ({discount_percent}%)")
        self.lbl_ongkir_val.configure(text=f"Rp {ongkir:,.0f}")
        self.lbl_total_val.configure(text=f"Rp {total:,.0f}")
            
        self.calculate_change()
        
    def calculate_change(self):
        if self.pay_combo.get() != "Tunai":
            return
            
        subtotal = sum(item['qty'] * item['price'] for item in self.cart.values())
        
        tier = self.tier_combo.get()
        discount_percent = 0
        # Biasa: 2% per kelipatan Rp 100.000
        if "Biasa" in tier:
            discount_percent = int(subtotal // 100000) * 2
        elif tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
            points = self.selected_member['member_points']
            # 1% per 2 poin
            discount_percent = points // 2
            
        if discount_percent > 100:
            discount_percent = 100
            
        discount_amount = (subtotal * discount_percent) / 100
        net_subtotal = subtotal - discount_amount
        
        ship_method = self.ship_combo.get()
        ongkir = 15000 if "Diantar" in ship_method else 0
        total = net_subtotal + ongkir
        
        cash_str = self.cash_entry.get().strip()
        if not cash_str:
            self.lbl_change_val.configure(text="Rp 0")
            return
            
        try:
            cash = float(cash_str)
            change = cash - total
            if change >= 0:
                self.lbl_change_val.configure(text=f"Rp {change:,.0f}", text_color=GREEN)
            else:
                self.lbl_change_val.configure(text=f"- Rp {abs(change):,.0f}", text_color=RED)
        except ValueError:
            self.lbl_change_val.configure(text="Rp 0")

    def process_checkout(self):
        if not self.cart:
            messagebox.showerror("Error", "Keranjang belanja masih kosong.", parent=self)
            return
            
        subtotal = sum(item['qty'] * item['price'] for item in self.cart.values())
        tier = self.tier_combo.get()
        
        discount_percent = 0
        points_used = 0
        points_earned = 0
        
        # Biasa: 2% per kelipatan Rp 100.000
        if "Biasa" in tier:
            discount_percent = int(subtotal // 100000) * 2
        elif tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
            points = self.selected_member['member_points']
            # 1% per 2 poin
            usable_pairs = points // 2
            discount_percent = usable_pairs
            points_used = usable_pairs * 2
            
        if discount_percent > 100:
            discount_percent = 100
            
        discount_amount = (subtotal * discount_percent) / 100
        net_subtotal = subtotal - discount_amount
        
        ship_method = self.ship_combo.get()
        shipping_cost = 15000 if "Diantar" in ship_method else 0
        total = net_subtotal + shipping_cost
        
        if tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
            points_earned = int(net_subtotal // 20000)
            
        pay_method = self.pay_combo.get()
        cash_paid = 0
        
        if pay_method == "Tunai":
            cash_str = self.cash_entry.get().strip()
            if not cash_str:
                messagebox.showerror("Validasi", "Masukkan nominal uang tunai yang dibayar.", parent=self)
                return
            try:
                cash_paid = float(cash_str)
                if cash_paid < total:
                    messagebox.showerror("Validasi", "Uang dibayar kurang dari total belanja.", parent=self)
                    return
            except ValueError:
                messagebox.showerror("Validasi", "Masukkan nominal uang tunai yang valid.", parent=self)
                return
                
        # Resolve Customer — always Pelanggan Umum for non-member
        if tier == "Member" and self.selected_member:
            cust_name = self.selected_member['name']
            cust_user_id = self.selected_member['id']
        else:
            cust_name = "Pelanggan Umum"
            cust_user_id = self.customers_map.get("Pelanggan Umum (Walk-in)", 0)
            if cust_user_id == 0:
                cust_list = get_customers()
                umum = next((c for c in cust_list if c['name'] == 'Pelanggan Umum'), None)
                if umum:
                    cust_user_id = umum['id']
                    
        address = "Ambil di Toko"
        if shipping_cost > 0:
            address = "Kirim ke Alamat Pelanggan"
            
        cart_items_list = [{'product_id': item['id'], 'qty': item['qty'], 'price': item['price']} for item in self.cart.values()]
        
        success, res_inv, total_val = create_order(
            customer_user_id=cust_user_id,
            customer_name=cust_name,
            shipping_address=address,
            shipping_method="Ambil di Tempat" if shipping_cost == 0 else "Diantar",
            shipping_cost=shipping_cost,
            cart_items=cart_items_list,
            payment_method=pay_method,
            notes=f"Penjualan Tipe: {tier}"
        )
        
        if success:
            member_info = ""
            if tier == "Member" and self.selected_member and self.selected_member['status'] != 'tidak aktif':
                points_earned = int(net_subtotal // 20000)
                sisa_poin = (self.selected_member['member_points'] - points_used) + points_earned
                member_info = f"Poin Terpakai: {points_used}\nPoin Baru: +{points_earned}\nSisa Poin: {sisa_poin}"
                
            invoice_data = {
                'invoice_no': res_inv,
                'cashier': self.controller.logged_in_user['name'],
                'customer': cust_name,
                'items': list(self.cart.values()),
                'raw_subtotal': subtotal,
                'discount_percent': discount_percent,
                'discount_amount': discount_amount,
                'shipping_cost': shipping_cost,
                'total': total,
                'payment_method': pay_method,
                'cash_received': cash_paid,
                'change': cash_paid - total if pay_method == "Tunai" else 0,
                'member_info': member_info
            }
            
            # Reset Cart and View State
            self.cart.clear()
            self.selected_member = None
            self.member_id_entry.delete(0, "end")
            self.lbl_member_info.configure(text="")
            self.tier_combo.set("Biasa")
            self.on_tier_changed()
            
            self.rebuild_cart_widgets()
            self.recalculate_totals()
            self.cash_entry.delete(0, "end")
            
            self.load_catalog()
            self.controller.refresh_stats()
            
            # Open Receipt
            ReceiptDialog(self.winfo_toplevel(), invoice_data)
        else:
            messagebox.showerror("Error DB", f"Gagal memproses transaksi: {res_inv}", parent=self)

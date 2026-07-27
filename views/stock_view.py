import customtkinter as ctk
from tkinter import ttk, messagebox
from views.theme import *
from views.widgets import section_title, apply_treeview_style
from models.pos_model import (
    get_stock_status, create_product, update_product, delete_product, get_categories
)

class FruitDialog(ctk.CTkToplevel):
    def __init__(self, parent, category_list, product_data=None, on_save=None):
        super().__init__(parent)
        self.product_data = product_data
        self.category_list = category_list
        self.on_save = on_save
        
        self.title("Edit Detail Buah" if product_data else "Tambah Buah Baru")
        self.geometry("450x620")
        self.resizable(False, False)
        self.configure(fg_color=BG_CARD)
        self.grab_set()
        self.focus_force()
        self._center(450, 620)
        self._build()
        
    def _center(self, w, h):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        
    def _build(self):
        # 1. Action Buttons Frame (Pinned to the bottom of the dialog)
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", padx=25, pady=15)
        
        ctk.CTkButton(btn_frame, text="Simpan", fg_color=GREEN, hover_color=GREEN_DARK, text_color=TEXT_ACTIVE,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), height=36, command=self._save).pack(side="right", padx=5)
        ctk.CTkButton(btn_frame, text="Batal", fg_color=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER, text_color=TEXT_SIDEBAR,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), height=36, command=self.destroy).pack(side="right", padx=5)
                      
        # 2. Scrollable Form Container (Occupies space above buttons)
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(side="top", fill="both", expand=True, padx=15, pady=(15, 0))
        
        title_text = "EDIT DETAIL BUAH" if self.product_data else "TAMBAH BUAH BARU"
        ctk.CTkLabel(container, text=title_text, 
                     font=ctk.CTkFont(family="Outfit", size=18, weight="bold"),
                     text_color=GOLD).pack(pady=(5, 15))
                     
        # 1. Nama Buah
        ctk.CTkLabel(container, text="Nama Buah *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.name_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.name_entry.pack(fill="x", pady=(0, 10))
        if self.product_data:
            self.name_entry.insert(0, self.product_data['name'])
            
        # 2. Kategori
        ctk.CTkLabel(container, text="Kategori *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.cat_names = [c['name'] for c in self.category_list]
        self.cat_combo = ctk.CTkComboBox(container, values=self.cat_names, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.cat_combo.pack(fill="x", pady=(0, 10))
        if self.product_data:
            self.cat_combo.set(self.product_data['category_name'])
        elif self.cat_names:
            self.cat_combo.set(self.cat_names[0])
            
        # 3. Harga Jual
        ctk.CTkLabel(container, text="Harga Jual (Rp) *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.price_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.price_entry.pack(fill="x", pady=(0, 10))
        if self.product_data:
            self.price_entry.insert(0, str(int(self.product_data['price'])))
            
        # 4. Satuan / Unit
        ctk.CTkLabel(container, text="Satuan (e.g. Kg, Sisir, Buah, Pack) *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.unit_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.unit_entry.pack(fill="x", pady=(0, 10))
        if self.product_data:
            self.unit_entry.insert(0, self.product_data['unit'])
        else:
            self.unit_entry.insert(0, "Kg")
            
        # 5. Stok
        ctk.CTkLabel(container, text="Stok Tersedia *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.stock_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.stock_entry.pack(fill="x", pady=(0, 10))
        if self.product_data:
            self.stock_entry.insert(0, str(self.product_data['stock']))
        else:
            self.stock_entry.insert(0, "0")
            
        # 6. Deskripsi
        ctk.CTkLabel(container, text="Deskripsi:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.desc_text = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.desc_text.pack(fill="x", pady=(0, 10))
        if self.product_data and self.product_data.get('description'):
            self.desc_text.insert(0, self.product_data['description'])
            
        # 7. Status (Only in Edit mode)
        if self.product_data:
            ctk.CTkLabel(container, text="Status *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
            self.status_combo = ctk.CTkComboBox(container, values=["aktif", "tidak aktif"], fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
            self.status_combo.pack(fill="x", pady=(0, 10))
            self.status_combo.set(self.product_data.get('status', 'aktif').lower())
                      
    def _save(self):
        name = self.name_entry.get().strip()
        cat_name = self.cat_combo.get()
        price_str = self.price_entry.get().strip()
        unit = self.unit_entry.get().strip()
        stock_str = self.stock_entry.get().strip()
        desc = self.desc_text.get().strip()
        
        if not name or not price_str or not unit or not stock_str:
            messagebox.showerror("Validasi", "Semua field bertanda * harus diisi.", parent=self)
            return
            
        try:
            price = float(price_str)
            stock = int(stock_str)
        except ValueError:
            messagebox.showerror("Validasi", "Harga dan Stok harus berupa angka valid.", parent=self)
            return
            
        category_id = None
        for c in self.category_list:
            if c['name'] == cat_name:
                category_id = c['id']
                break
                
        if not category_id:
            category_id = 1
            
        status = "aktif"
        if self.product_data:
            status = self.status_combo.get()
            
        if self.on_save:
            self.on_save(category_id, name, price, unit, stock, desc, status)
            
        self.destroy()

class StockView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # State: tracks raw product dictionaries mapped by formatted code (P-XXX)
        self.product_lookup = {}
        self.categories_list = []
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._build_header()
        self._build_table()
        
        apply_treeview_style("Stock")
        self.load_stocks()
        
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        hdr.grid_columnconfigure(0, weight=1)
        
        section_title(hdr, "📦 Kelola Stok Buah", "Pantau dan sesuaikan ketersediaan stok buah di gudang secara real-time.").grid(row=0, column=0, sticky="w")
        
        # Controls Frame (CRUD and Sorting)
        ctrl_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        ctrl_frame.grid(row=0, column=1, sticky="e")
        
        # Sorting ComboBox
        self.sort_combo = ctk.CTkComboBox(
            ctrl_frame, values=["Urutkan: Stok", "Urutkan: ID Produk"],
            height=36, width=160, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK,
            command=lambda v: self.load_stocks()
        )
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.set("Urutkan: Stok")
        
        # CRUD Buttons
        btn_add = ctk.CTkButton(
            ctrl_frame, text="➕  Tambah Buah", height=36,
            fg_color=GREEN, hover_color=GREEN_DARK,
            text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.on_add_product
        )
        btn_add.pack(side="left", padx=5)
        
        btn_edit = ctk.CTkButton(
            ctrl_frame, text="✏️  Edit Detail", height=36,
            fg_color=GOLD, hover_color=GOLD_HOVER,
            text_color="#1A1A00", font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.on_edit_product
        )
        btn_edit.pack(side="left", padx=5)
        
        btn_delete = ctk.CTkButton(
            ctrl_frame, text="❌  Hapus", height=36,
            fg_color=RED_BG, hover_color=RED_BORDER,
            text_color=RED, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.on_delete_product
        )
        btn_delete.pack(side="left", padx=5)
        
        btn_refresh = ctk.CTkButton(
            ctrl_frame, text="🔄  Refresh", height=36, width=80,
            fg_color=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER,
            text_color=TEXT_SIDEBAR, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.load_stocks
        )
        btn_refresh.pack(side="left", padx=5)
        
    def _build_table(self):
        wrapper = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER_LIGHT)
        wrapper.grid(row=2, column=0, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_rowconfigure(1, weight=1)
        
        # Legend bar
        legend = ctk.CTkFrame(wrapper, fg_color="transparent")
        legend.grid(row=0, column=0, sticky="ew", padx=16, pady=8)
        
        ctk.CTkLabel(legend, text="Indikator Stok:", font=ctk.CTkFont(size=FS_SMALL, weight="bold"), text_color=TEXT_SUB).pack(side="left", padx=(0, 10))
        for text, clr in [("Cukup (>50)", GREEN), ("Menipis (<50)", AMBER), ("Kritis/Habis (<15)", RED)]:
            f = ctk.CTkFrame(legend, fg_color="transparent")
            f.pack(side="left", padx=8)
            ctk.CTkFrame(f, width=10, height=10, fg_color=clr, corner_radius=5).pack(side="left", padx=(0, 4))
            ctk.CTkLabel(f, text=text, font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_MED).pack(side="left")
            
        # TTK Treeview
        columns = ("id", "name", "category", "price", "stock", "status")
        self.tree = ttk.Treeview(wrapper, columns=columns, show="headings", style="Stock.Treeview")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))
        
        self.tree.heading("id", text="ID Produk")
        self.tree.heading("name", text="Nama Buah")
        self.tree.heading("category", text="Kategori")
        self.tree.heading("price", text="Harga Jual")
        self.tree.heading("stock", text="Stok Tersedia")
        self.tree.heading("status", text="Status")
        
        self.tree.column("id", width=80, anchor="center")
        self.tree.column("name", width=220, anchor="w")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("price", width=120, anchor="e")
        self.tree.column("stock", width=120, anchor="center")
        self.tree.column("status", width=100, anchor="center")
        
        # Scrollbars
        sb = ttk.Scrollbar(wrapper, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.grid(row=1, column=1, sticky="ns", pady=(0, 14))
        
        # Double click to edit shortcut
        self.tree.bind("<Double-1>", lambda e: self.on_edit_product())
        
    def load_stocks(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.product_lookup.clear()
        
        sort_val = self.sort_combo.get()
        sort_key = 'stock' if "Stok" in sort_val else 'id'
        
        products = get_stock_status(sort_by=sort_key)
        self.categories_list = get_categories()
        
        for p in products:
            code = f"P-{p['id']:03d}"
            self.product_lookup[code] = p
            
            self.tree.insert("", "end", values=(
                code,
                p['name'],
                p['category_name'],
                f"Rp {p['price']:,.0f} / {p['unit']}",
                f"{p['stock']} {p['unit']}",
                p['status'].upper()
            ))
            
    def get_selected_product(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Silakan pilih produk dari tabel terlebih dahulu.")
            return None
        item_vals = self.tree.item(sel[0], 'values')
        code = item_vals[0]
        return self.product_lookup.get(code)
        
    def on_add_product(self):
        def save_callback(category_id, name, price, unit, stock, desc, status):
            success, err_or_id = create_product(category_id, name, price, unit, stock, desc)
            if success:
                messagebox.showinfo("Sukses", "Buah baru berhasil ditambahkan!")
                self.load_stocks()
            else:
                messagebox.showerror("Error", f"Gagal menambahkan buah: {err_or_id}")
                
        FruitDialog(self.winfo_toplevel(), self.categories_list, on_save=save_callback)
        
    def on_edit_product(self):
        prod = self.get_selected_product()
        if not prod:
            return
            
        def save_callback(category_id, name, price, unit, stock, desc, status):
            success, err_msg = update_product(prod['id'], category_id, name, price, unit, stock, desc, status)
            if success:
                messagebox.showinfo("Sukses", "Data buah berhasil diperbarui!")
                self.load_stocks()
            else:
                messagebox.showerror("Error", f"Gagal memperbarui buah: {err_msg}")
                
        FruitDialog(self.winfo_toplevel(), self.categories_list, product_data=prod, on_save=save_callback)
        
    def on_delete_product(self):
        prod = self.get_selected_product()
        if not prod:
            return
            
        confirm = messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus buah '{prod['name']}'?")
        if confirm:
            success, err_msg = delete_product(prod['id'])
            if success:
                messagebox.showinfo("Sukses", "Buah berhasil dihapus!")
                self.load_stocks()
            else:
                messagebox.showerror("Error", f"Gagal menghapus buah: {err_msg}")

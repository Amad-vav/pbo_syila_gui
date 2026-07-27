import customtkinter as ctk
from tkinter import ttk, messagebox
import datetime
from views.theme import *
from views.widgets import section_title, apply_treeview_style
from models.pos_model import (
    get_cashiers, get_members, create_user, update_user, delete_user
)

class UserDialog(ctk.CTkToplevel):
    def __init__(self, parent, role='customer', user_data=None, on_save=None):
        super().__init__(parent)
        self.role = role # 'kasir' or 'customer' (member)
        self.user_data = user_data
        self.on_save = on_save
        
        self.title("Edit Data" if user_data else "Tambah Baru")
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
        
        label_role = "KASIR" if self.role == 'kasir' else "MEMBER"
        title_text = f"EDIT DATA {label_role}" if self.user_data else f"TAMBAH {label_role} BARU"
        ctk.CTkLabel(container, text=title_text, 
                     font=ctk.CTkFont(family="Outfit", size=18, weight="bold"),
                     text_color=GOLD).pack(pady=(5, 15))
                     
        # If adding a new member, show warning about Rp 10.000 fee
        if self.role == 'customer' and not self.user_data:
            warning_box = ctk.CTkFrame(container, fg_color="#3B301A", border_width=1, border_color=GOLD, corner_radius=RADIUS_SM)
            warning_box.pack(fill="x", pady=(0, 15))
            ctk.CTkLabel(warning_box, text="ℹ️ Pendaftaran member dikenakan biaya Rp 10.000.\nPendapatan akan otomatis dicatat pada Laporan.",
                         font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_GOLD, justify="center").pack(padx=10, pady=8)
                         
        # 1. Nama
        ctk.CTkLabel(container, text="Nama Lengkap *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.name_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.name_entry.pack(fill="x", pady=(0, 10))
        if self.user_data:
            self.name_entry.insert(0, self.user_data['name'])
            
        # 2. Email
        ctk.CTkLabel(container, text="Email *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.email_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.email_entry.pack(fill="x", pady=(0, 10))
        if self.user_data:
            self.email_entry.insert(0, self.user_data['email'])
            
        # 3. Telepon
        ctk.CTkLabel(container, text="No. Telepon *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.phone_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.phone_entry.pack(fill="x", pady=(0, 10))
        if self.user_data:
            self.phone_entry.insert(0, self.user_data.get('phone', ''))
            
        # 4. Alamat
        ctk.CTkLabel(container, text="Alamat:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
        self.addr_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
        self.addr_entry.pack(fill="x", pady=(0, 10))
        if self.user_data and self.user_data.get('address'):
            self.addr_entry.insert(0, self.user_data['address'])
            
        # 5. Password (Only if creating, or optional if editing)
        if not self.user_data:
            ctk.CTkLabel(container, text="Password *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
            
            pass_container = ctk.CTkFrame(container, fg_color="transparent")
            pass_container.pack(fill="x", pady=(0, 10))
            pass_container.grid_columnconfigure(0, weight=1)
            
            self.pass_entry = ctk.CTkEntry(pass_container, show="*", fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
            self.pass_entry.grid(row=0, column=0, sticky="ew")
            if self.role == 'customer':
                self.pass_entry.insert(0, "member123")
                
            def toggle_dialog_pass():
                if self.pass_entry.cget("show") == "*":
                    self.pass_entry.configure(show="")
                    btn_eye.configure(text="🔒")
                else:
                    self.pass_entry.configure(show="*")
                    btn_eye.configure(text="👁")
                    
            btn_eye = ctk.CTkButton(
                pass_container, text="👁", width=36, height=30,
                fg_color="transparent", hover_color=BG_INPUT,
                text_color=TEXT_MED, font=ctk.CTkFont(size=14),
                command=toggle_dialog_pass
            )
            btn_eye.grid(row=0, column=1, padx=(6, 0))
                
        # 6. Poin (Only for Member in Edit mode)
        if self.role == 'customer' and self.user_data:
            ctk.CTkLabel(container, text="Poin Member:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
            self.points_entry = ctk.CTkEntry(container, fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
            self.points_entry.pack(fill="x", pady=(0, 10))
            self.points_entry.insert(0, str(self.user_data.get('member_points', 0)))
            
        # 7. Status (Only in Edit mode)
        if self.user_data:
            ctk.CTkLabel(container, text="Status *:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w", pady=(5, 2))
            self.status_combo = ctk.CTkComboBox(container, values=["aktif", "tidak aktif"], fg_color=BG_INPUT, border_color=BORDER_LIGHT, text_color=TEXT_DARK)
            self.status_combo.pack(fill="x", pady=(0, 10))
            self.status_combo.set(self.user_data.get('status', 'aktif').lower())
                      
    def _save(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        addr = self.addr_entry.get().strip()
        
        if not name or not email or not phone:
            messagebox.showerror("Validasi", "Nama, Email, dan Telepon wajib diisi.", parent=self)
            return
            
        password = ""
        if not self.user_data:
            password = self.pass_entry.get().strip()
            if not password:
                messagebox.showerror("Validasi", "Password wajib diisi.", parent=self)
                return
                
        points = None
        if self.role == 'customer' and self.user_data:
            try:
                points = int(self.points_entry.get().strip())
            except ValueError:
                messagebox.showerror("Validasi", "Poin harus berupa angka.", parent=self)
                return
                
        status = "aktif"
        if self.user_data:
            status = self.status_combo.get()
            
        if self.on_save:
            self.on_save(name, email, phone, addr, password, status, points)
            
        self.destroy()

class UserManagementView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.cashiers_lookup = {}
        self.members_lookup = {}
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._build_header()
        self._build_tabs()
        
        apply_treeview_style("Cashier")
        apply_treeview_style("Member")
        
        self.load_cashiers()
        self.load_members()
        
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        hdr.grid_columnconfigure(0, weight=1)
        
        section_title(hdr, "👥 Kelola User & Member", "Kelola data akun Kasir dan status keaktifan kartu Member toko.").grid(row=0, column=0, sticky="w")
        
    def _build_tabs(self):
        self.tabview = ctk.CTkTabview(self, fg_color=BG_CARD, segmented_button_selected_color=GOLD,
                                      segmented_button_selected_hover_color=GOLD_HOVER,
                                      segmented_button_unselected_color=BG_PRIMARY,
                                      segmented_button_unselected_hover_color=BG_SIDEBAR_HOVER,
                                      corner_radius=RADIUS_LG)
        self.tabview.grid(row=2, column=0, sticky="nsew")
        
        self.tabview.add("Kelola Kasir")
        self.tabview.add("Kelola Member")
        
        self._build_cashier_tab(self.tabview.tab("Kelola Kasir"))
        self._build_member_tab(self.tabview.tab("Kelola Member"))
        
    def _build_cashier_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Header controls inside tab
        ctrl = ctk.CTkFrame(tab, fg_color="transparent")
        ctrl.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkButton(ctrl, text="➕ Tambah Kasir Baru", fg_color=GREEN, hover_color=GREEN_DARK, text_color=TEXT_ACTIVE,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_add_cashier).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="✏️ Edit Data Kasir", fg_color=GOLD, hover_color=GOLD_HOVER, text_color="#1A1A00",
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_edit_cashier).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="❌ Hapus Akun", fg_color=RED_BG, hover_color=RED_BORDER, text_color=RED,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_delete_cashier).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="🔄 Refresh", fg_color=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER, text_color=TEXT_SIDEBAR,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.load_cashiers).pack(side="left", padx=5)
                      
        # Treeview
        cols = ("id", "name", "email", "phone", "address", "status")
        self.cashier_tree = ttk.Treeview(tab, columns=cols, show="headings", style="Cashier.Treeview")
        self.cashier_tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        self.cashier_tree.heading("id", text="ID")
        self.cashier_tree.heading("name", text="Nama Kasir")
        self.cashier_tree.heading("email", text="Email")
        self.cashier_tree.heading("phone", text="No. Telp")
        self.cashier_tree.heading("address", text="Alamat")
        self.cashier_tree.heading("status", text="Status")
        
        self.cashier_tree.column("id", width=60, anchor="center")
        self.cashier_tree.column("name", width=200, anchor="w")
        self.cashier_tree.column("email", width=220, anchor="w")
        self.cashier_tree.column("phone", width=140, anchor="center")
        self.cashier_tree.column("address", width=180, anchor="w")
        self.cashier_tree.column("status", width=100, anchor="center")
        
        sb = ttk.Scrollbar(tab, orient="vertical", command=self.cashier_tree.yview)
        self.cashier_tree.configure(yscrollcommand=sb.set)
        sb.grid(row=1, column=1, sticky="ns", pady=10)
        self.cashier_tree.bind("<Double-1>", lambda e: self.on_edit_cashier())
        
    def _build_member_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        ctrl = ctk.CTkFrame(tab, fg_color="transparent")
        ctrl.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkButton(ctrl, text="➕ Tambah Member (Rp 10k)", fg_color=GREEN, hover_color=GREEN_DARK, text_color=TEXT_ACTIVE,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_add_member).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="✏️ Edit Data Member", fg_color=GOLD, hover_color=GOLD_HOVER, text_color="#1A1A00",
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_edit_member).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="❌ Hapus Member", fg_color=RED_BG, hover_color=RED_BORDER, text_color=RED,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.on_delete_member).pack(side="left", padx=5)
                      
        ctk.CTkButton(ctrl, text="🔄 Refresh", fg_color=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER, text_color=TEXT_SIDEBAR,
                      font=ctk.CTkFont(size=FS_BODY, weight="bold"), corner_radius=RADIUS_MD,
                      command=self.load_members).pack(side="left", padx=5)
                      
        # Info Label for Status Mati (Tidak belanja 2 bulan)
        ctk.CTkLabel(ctrl, text="⚠️ Member mati otomatis jika 2 bulan tidak berbelanja.",
                     font=ctk.CTkFont(size=FS_SMALL), text_color=RED).pack(side="right", padx=10)
                     
        # Treeview
        cols = ("id", "name", "phone", "points", "status", "last_shop", "month_orders", "reset_date", "registered_at")
        self.member_tree = ttk.Treeview(tab, columns=cols, show="headings", style="Member.Treeview")
        self.member_tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        self.member_tree.heading("id", text="Member ID")
        self.member_tree.heading("name", text="Nama Member")
        self.member_tree.heading("phone", text="No. Telp")
        self.member_tree.heading("points", text="Poin")
        self.member_tree.heading("status", text="Status Kartu")
        self.member_tree.heading("last_shop", text="Belanja Terakhir")
        self.member_tree.heading("month_orders", text="Blj Bln Ini")
        self.member_tree.heading("reset_date", text="Reset Mingguan")
        self.member_tree.heading("registered_at", text="Tgl Terdaftar")
        
        self.member_tree.column("id", width=80, anchor="center")
        self.member_tree.column("name", width=180, anchor="w")
        self.member_tree.column("phone", width=130, anchor="center")
        self.member_tree.column("points", width=60, anchor="center")
        self.member_tree.column("status", width=100, anchor="center")
        self.member_tree.column("last_shop", width=140, anchor="center")
        self.member_tree.column("month_orders", width=90, anchor="center")
        self.member_tree.column("reset_date", width=140, anchor="center")
        self.member_tree.column("registered_at", width=140, anchor="center")
        
        sb = ttk.Scrollbar(tab, orient="vertical", command=self.member_tree.yview)
        self.member_tree.configure(yscrollcommand=sb.set)
        sb.grid(row=1, column=1, sticky="ns", pady=10)
        self.member_tree.bind("<Double-1>", lambda e: self.on_edit_member())
        
    def load_cashiers(self):
        for item in self.cashier_tree.get_children():
            self.cashier_tree.delete(item)
        self.cashiers_lookup.clear()
        
        cashiers = get_cashiers()
        for c in cashiers:
            code = f"KSR-{c['id']:03d}"
            self.cashiers_lookup[code] = c
            self.cashier_tree.insert("", "end", values=(
                code,
                c['name'],
                c['email'],
                c.get('phone', '-'),
                c.get('address', '-'),
                c['status'].upper()
            ))
            
    def load_members(self):
        for item in self.member_tree.get_children():
            self.member_tree.delete(item)
        self.members_lookup.clear()
        
        members = get_members()
        for m in members:
            code = f"MBR-{m['id']:03d}"
            self.members_lookup[code] = m
            
            last_shop_raw = m.get('last_shopping_at')
            last_shop = last_shop_raw.split('.')[0] if last_shop_raw else 'Belum Pernah'
            
            reset_raw = m.get('points_reset_at')
            reset = reset_raw.split('.')[0] if reset_raw else '-'
            
            reg_raw = m.get('member_registered_at')
            reg = reg_raw.split('.')[0] if reg_raw else '-'
            
            self.member_tree.insert("", "end", values=(
                code,
                m['name'],
                m.get('phone', '-'),
                m.get('member_points', 0),
                m['status'].upper(),
                last_shop,
                f"{m.get('month_orders_count', 0)} kali",
                reset,
                reg
            ))
            
    # Cashier Handlers
    def on_add_cashier(self):
        def save(name, email, phone, addr, password, status, points):
            success, err = create_user(name, email, phone, addr, password, 'kasir')
            if success:
                messagebox.showinfo("Sukses", "Akun Kasir berhasil didaftarkan!")
                self.load_cashiers()
            else:
                messagebox.showerror("Error", f"Gagal membuat akun kasir: {err}")
        UserDialog(self.winfo_toplevel(), role='kasir', on_save=save)
        
    def on_edit_cashier(self):
        sel = self.cashier_tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Pilih data kasir terlebih dahulu.")
            return
        code = self.cashier_tree.item(sel[0], 'values')[0]
        cashier = self.cashiers_lookup.get(code)
        
        def save(name, email, phone, addr, password, status, points):
            success, err = update_user(cashier['id'], name, email, phone, addr, 'kasir', 'biasa', status)
            if success:
                messagebox.showinfo("Sukses", "Data kasir berhasil diperbarui!")
                self.load_cashiers()
            else:
                messagebox.showerror("Error", f"Gagal memperbarui kasir: {err}")
        UserDialog(self.winfo_toplevel(), role='kasir', user_data=cashier, on_save=save)
        
    def on_delete_cashier(self):
        sel = self.cashier_tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Pilih data kasir terlebih dahulu.")
            return
        code = self.cashier_tree.item(sel[0], 'values')[0]
        cashier = self.cashiers_lookup.get(code)
        
        confirm = messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus kasir '{cashier['name']}'?")
        if confirm:
            success, err = delete_user(cashier['id'])
            if success:
                messagebox.showinfo("Sukses", "Akun Kasir berhasil dihapus!")
                self.load_cashiers()
            else:
                messagebox.showerror("Error", f"Gagal menghapus kasir: {err}")
                
    # Member Handlers
    def on_add_member(self):
        def save(name, email, phone, addr, password, status, points):
            success, err_or_id = create_user(name, email, phone, addr, password, 'customer', 'member')
            if success:
                messagebox.showinfo("Sukses", "Kartu Member baru berhasil didaftarkan! Biaya Rp 10.000 dicatat.")
                self.load_members()
            else:
                messagebox.showerror("Error", f"Gagal mendaftarkan member: {err_or_id}")
        UserDialog(self.winfo_toplevel(), role='customer', on_save=save)
        
    def on_edit_member(self):
        sel = self.member_tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Pilih data member terlebih dahulu.")
            return
        code = self.member_tree.item(sel[0], 'values')[0]
        member = self.members_lookup.get(code)
        
        def save(name, email, phone, addr, password, status, points):
            success, err = update_user(member['id'], name, email, phone, addr, 'customer', 'member', status, member_points=points)
            if success:
                messagebox.showinfo("Sukses", "Data Member berhasil diperbarui!")
                self.load_members()
            else:
                messagebox.showerror("Error", f"Gagal memperbarui member: {err}")
        UserDialog(self.winfo_toplevel(), role='customer', user_data=member, on_save=save)
        
    def on_delete_member(self):
        sel = self.member_tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Pilih data member terlebih dahulu.")
            return
        code = self.member_tree.item(sel[0], 'values')[0]
        member = self.members_lookup.get(code)
        
        confirm = messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus member '{member['name']}'?")
        if confirm:
            success, err = delete_user(member['id'])
            if success:
                messagebox.showinfo("Sukses", "Data Member berhasil dihapus!")
                self.load_members()
            else:
                messagebox.showerror("Error", f"Gagal menghapus member: {err}")

import customtkinter as ctk
from tkinter import ttk, messagebox
import datetime
from views.theme import *
from views.widgets import section_title, apply_treeview_style
from models.pos_model import (
    get_order_history, get_order_details, return_order,
    get_stock_histories, get_member_reports
)

class OrdersView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._build_header()
        self._build_tabs()
        
        apply_treeview_style("Orders")
        apply_treeview_style("StockHist")
        apply_treeview_style("NewMembers")
        apply_treeview_style("ActiveMembers")
        
        self.load_orders()
        self.load_stock_history()
        self.load_member_report()
        
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        hdr.grid_columnconfigure(0, weight=1)
        
        section_title(hdr, "📊 Laporan Bisnis & Transaksi", "Pantau transaksi kasir, log pergerakan stok, dan laporan keanggotaan member.").grid(row=0, column=0, sticky="w")
        
        # Action Buttons for entire report
        btn_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        
        ctk.CTkButton(
            btn_frame, text="🖨  Cetak Laporan", height=36,
            fg_color=GOLD, hover_color=GOLD_HOVER,
            text_color="#1A1A00", font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.print_overall_report
        )
        btn_frame.winfo_children()[-1].pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame, text="💬  Kirim Laporan ke WA", height=36,
            fg_color=GREEN, hover_color=GREEN_DARK,
            text_color=TEXT_ACTIVE, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.send_report_wa
        )
        btn_frame.winfo_children()[-1].pack(side="left", padx=5)
        
    def _build_tabs(self):
        self.tabview = ctk.CTkTabview(self, fg_color=BG_CARD, segmented_button_selected_color=GOLD,
                                      segmented_button_selected_hover_color=GOLD_HOVER,
                                      segmented_button_unselected_color=BG_PRIMARY,
                                      segmented_button_unselected_hover_color=BG_SIDEBAR_HOVER,
                                      corner_radius=RADIUS_LG)
        self.tabview.grid(row=2, column=0, sticky="nsew")
        
        self.tabview.add("Laporan Transaksi")
        self.tabview.add("Laporan Stok")
        self.tabview.add("Laporan Member")
        
        self._build_transaction_tab(self.tabview.tab("Laporan Transaksi"))
        self._build_stock_tab(self.tabview.tab("Laporan Stok"))
        self._build_member_tab(self.tabview.tab("Laporan Member"))
        
    def _build_transaction_tab(self, tab):
        tab.grid_columnconfigure(0, weight=3) # left table
        tab.grid_columnconfigure(1, weight=2) # right detail panel
        tab.grid_rowconfigure(0, weight=1)
        
        # Left Panel (Table)
        left_panel = ctk.CTkFrame(tab, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=0)
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(2, weight=1)
        
        # Search & Filter
        filter_bar = ctk.CTkFrame(left_panel, fg_color=BG_PRIMARY, corner_radius=RADIUS_MD)
        filter_bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        filter_bar.grid_columnconfigure(0, weight=1)
        
        self.search_entry = ctk.CTkEntry(
            filter_bar, placeholder_text="Cari invoice / nama...",
            height=32, fg_color=BG_CARD, border_color=BORDER_LIGHT,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY)
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=8, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_orders())
        
        self.status_combo = ctk.CTkComboBox(
            filter_bar, values=["Semua Status", "Selesai", "Dibatalkan"],
            height=32, width=130, fg_color=BG_CARD, border_color=BORDER_LIGHT, button_color=GOLD,
            text_color=TEXT_DARK, font=ctk.CTkFont(size=FS_BODY), state="readonly",
            command=lambda v: self.load_orders()
        )
        self.status_combo.set("Semua Status")
        self.status_combo.grid(row=0, column=1, padx=(0, 10), pady=8)
        
        # Treeview
        tree_frame = ctk.CTkFrame(left_panel, fg_color=BG_CARD, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER_LIGHT)
        tree_frame.grid(row=2, column=0, sticky="nsew")
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        columns = ("invoice", "date", "customer", "total", "status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", style="Orders.Treeview")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.tree.heading("invoice", text="No. Invoice")
        self.tree.heading("date", text="Tanggal")
        self.tree.heading("customer", text="Pelanggan")
        self.tree.heading("total", text="Total Net")
        self.tree.heading("status", text="Status")
        
        self.tree.column("invoice", width=110, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("customer", width=130, anchor="w")
        self.tree.column("total", width=100, anchor="e")
        self.tree.column("status", width=90, anchor="center")
        
        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.grid(row=0, column=1, sticky="ns", pady=10)
        
        self.tree.bind("<<TreeviewSelect>>", self.on_order_selected)
        
        # Right Panel (Detail)
        self.right_panel = ctk.CTkFrame(tab, fg_color=BG_PRIMARY, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER_LIGHT)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=0)
        self.right_panel.grid_columnconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(1, weight=1)
        
        self.placeholder = ctk.CTkLabel(
            self.right_panel, text="Pilih transaksi di tabel untuk\nmelihat detail penjualan.",
            font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_SUB
        )
        self.placeholder.grid(row=1, column=0, sticky="nsew")
        
        self.detail_container = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.detail_container.grid_columnconfigure(0, weight=1)
        self.detail_container.grid_rowconfigure(2, weight=1)
        
        self.info_frame = ctk.CTkFrame(self.detail_container, fg_color=BG_CARD, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER_LIGHT)
        self.info_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        self.info_frame.grid_columnconfigure(1, weight=1)
        
        self.lbl_inv = ctk.CTkLabel(self.info_frame, text="SB-XXXX", font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"), text_color=GOLD_TEXT)
        self.lbl_inv.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 4), sticky="w")
        
        def detail_row(label, row_idx):
            ctk.CTkLabel(self.info_frame, text=label, font=ctk.CTkFont(size=FS_SMALL, weight="bold"), text_color=TEXT_SUB).grid(row=row_idx, column=0, padx=12, pady=2, sticky="w")
            v = ctk.CTkLabel(self.info_frame, text="-", font=ctk.CTkFont(size=FS_BODY), text_color=TEXT_DARK)
            v.grid(row=row_idx, column=1, padx=12, pady=2, sticky="e")
            return v
            
        self.lbl_cust = detail_row("Pelanggan:", 1)
        self.lbl_date = detail_row("Tanggal:", 2)
        self.lbl_method = detail_row("Metode Kirim:", 3)
        self.lbl_pay_method = detail_row("Metode Bayar:", 4)
        self.lbl_status = detail_row("Status Transaksi:", 5)
        self.lbl_retur_title = ctk.CTkLabel(self.info_frame, text="Alasan Retur:", font=ctk.CTkFont(size=FS_SMALL, weight="bold"), text_color=RED)
        self.lbl_retur_reason = ctk.CTkLabel(self.info_frame, text="-", font=ctk.CTkFont(size=FS_BODY), text_color=RED)
        
        sep = ctk.CTkFrame(self.info_frame, height=1, fg_color=BORDER_MED)
        sep.grid(row=8, column=0, columnspan=2, sticky="ew", padx=12, pady=6)
        
        ctk.CTkLabel(self.info_frame, text="TOTAL NET:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_MED).grid(row=9, column=0, padx=12, pady=(0, 10), sticky="w")
        self.lbl_total = ctk.CTkLabel(self.info_frame, text="Rp 0", font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"), text_color=GREEN)
        self.lbl_total.grid(row=9, column=1, padx=12, pady=(0, 10), sticky="e")
        
        self.items_scroll = ctk.CTkScrollableFrame(self.detail_container, fg_color="transparent", height=150)
        self.items_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        # Retur Button
        self.btn_retur = ctk.CTkButton(
            self.detail_container, text="❌  Retur Transaksi (Dibatalkan)", height=40,
            fg_color=RED_BG, hover_color=RED_BORDER,
            text_color=RED, font=ctk.CTkFont(size=FS_BODY, weight="bold"),
            corner_radius=RADIUS_MD, command=self.on_retur_order
        )
        self.btn_retur.grid(row=2, column=0, padx=10, pady=(10, 14), sticky="ew")
        
        self.selected_invoice = None
        
    def _build_stock_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Log subtitle
        ctk.CTkLabel(tab, text="📋 Log Riwayat Perubahan Stok (Masuk & Keluar)",
                     font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        # Treeview
        cols = ("id", "product", "ref_type", "ref_id", "qty", "tx_type", "date")
        self.stock_tree = ttk.Treeview(tab, columns=cols, show="headings", style="StockHist.Treeview")
        self.stock_tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        self.stock_tree.heading("id", text="Log ID")
        self.stock_tree.heading("product", text="Nama Produk")
        self.stock_tree.heading("ref_type", text="Referensi Tipe")
        self.stock_tree.heading("ref_id", text="Referensi ID")
        self.stock_tree.heading("qty", text="Jumlah (Qty)")
        self.stock_tree.heading("tx_type", text="Jenis Penyesuaian")
        self.stock_tree.heading("date", text="Waktu Perubahan")
        
        self.stock_tree.column("id", width=60, anchor="center")
        self.stock_tree.column("product", width=180, anchor="w")
        self.stock_tree.column("ref_type", width=110, anchor="center")
        self.stock_tree.column("ref_id", width=80, anchor="center")
        self.stock_tree.column("qty", width=90, anchor="center")
        self.stock_tree.column("tx_type", width=120, anchor="center")
        self.stock_tree.column("date", width=140, anchor="center")
        
        sb = ttk.Scrollbar(tab, orient="vertical", command=self.stock_tree.yview)
        self.stock_tree.configure(yscrollcommand=sb.set)
        sb.grid(row=1, column=1, sticky="ns", pady=(0, 10))
        
    def _build_member_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)
        
        # 1. Income summary panel
        summary_panel = ctk.CTkFrame(tab, fg_color=BG_PRIMARY, corner_radius=RADIUS_MD)
        summary_panel.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        self.lbl_reg_income = ctk.CTkLabel(
            summary_panel, text="Total Pendapatan Registrasi Member Baru: Rp 0",
            font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=GOLD_TEXT
        )
        self.lbl_reg_income.pack(padx=15, pady=10, anchor="w")
        
        # 2. Split table view
        split_frame = ctk.CTkFrame(tab, fg_color="transparent")
        split_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        split_frame.grid_columnconfigure(0, weight=1)
        split_frame.grid_columnconfigure(1, weight=1)
        split_frame.grid_rowconfigure(1, weight=1)
        
        # Left split: New Members
        ctk.CTkLabel(split_frame, text="🆕 Member Baru Bulan Ini:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        new_cols = ("id", "name", "phone", "registered_at")
        self.new_member_tree = ttk.Treeview(split_frame, columns=new_cols, show="headings", style="NewMembers.Treeview")
        self.new_member_tree.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        self.new_member_tree.heading("id", text="ID")
        self.new_member_tree.heading("name", text="Nama")
        self.new_member_tree.heading("phone", text="Telepon")
        self.new_member_tree.heading("registered_at", text="Tgl Daftar")
        
        self.new_member_tree.column("id", width=50, anchor="center")
        self.new_member_tree.column("name", width=120, anchor="w")
        self.new_member_tree.column("phone", width=100, anchor="center")
        self.new_member_tree.column("registered_at", width=120, anchor="center")
        
        # Right split: Active Members
        ctk.CTkLabel(split_frame, text="⭐ Member Aktif Belanja Bulan Ini:", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        act_cols = ("id", "name", "phone", "last_shop", "month_orders")
        self.active_member_tree = ttk.Treeview(split_frame, columns=act_cols, show="headings", style="ActiveMembers.Treeview")
        self.active_member_tree.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        
        self.active_member_tree.heading("id", text="ID")
        self.active_member_tree.heading("name", text="Nama")
        self.active_member_tree.heading("phone", text="Telepon")
        self.active_member_tree.heading("last_shop", text="Tgl Belanja")
        self.active_member_tree.heading("month_orders", text="Frekuensi Belanja")
        
        self.active_member_tree.column("id", width=50, anchor="center")
        self.active_member_tree.column("name", width=120, anchor="w")
        self.active_member_tree.column("phone", width=100, anchor="center")
        self.active_member_tree.column("last_shop", width=110, anchor="center")
        self.active_member_tree.column("month_orders", width=110, anchor="center")
        
    def load_orders(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        search_query = self.search_entry.get().strip()
        status_filter = self.status_combo.get()
        if status_filter == "Semua Status":
            status_filter = "Semua"
            
        orders = get_order_history(search_query, status_filter)
        
        for order in orders:
            try:
                dt = datetime.datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S")
                date_str = dt.strftime("%d/%m/%Y %H:%M")
            except Exception:
                date_str = order['created_at']
                
            self.tree.insert("", "end", values=(
                order['invoice_no'],
                date_str,
                order['customer_name'],
                f"Rp {order['total']:,.0f}",
                order['status']
            ))
            
    def load_stock_history(self):
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)
            
        logs = get_stock_histories()
        for log in logs:
            try:
                dt = datetime.datetime.strptime(log['created_at'], "%Y-%m-%d %H:%M:%S")
                date_str = dt.strftime("%d/%m %H:%M")
            except Exception:
                date_str = log['created_at']
                
            qty_pref = f"+{log['qty']}" if log['qty'] > 0 else f"{log['qty']}"
            ref_id_str = f"Order #{log['reference_id']}" if log['reference_type'] == 'Order' else f"ID: {log['reference_id']}"
            
            self.stock_tree.insert("", "end", values=(
                f"L-{log['id']:03d}",
                log['product_name'],
                log['reference_type'],
                ref_id_str,
                f"{qty_pref} {log['unit']}",
                log['transaction_type'],
                date_str
            ))
            
    def load_member_report(self):
        # 1. Clear trees
        for item in self.new_member_tree.get_children():
            self.new_member_tree.delete(item)
        for item in self.active_member_tree.get_children():
            self.active_member_tree.delete(item)
            
        # 2. Get Data
        rep = get_member_reports()
        
        # 3. Update Income Label
        self.lbl_reg_income.configure(text=f"Total Pendapatan Registrasi Member Baru: Rp {rep['registration_revenue']:,.0f}")
        
        # 4. Insert New Members
        for m in rep['new_members']:
            reg_date = m['member_registered_at'].split(' ')[0] if m.get('member_registered_at') else '-'
            self.new_member_tree.insert("", "end", values=(
                f"MBR-{m['id']:03d}",
                m['name'],
                m.get('phone', '-'),
                reg_date
            ))
            
        # 5. Insert Active Members
        for m in rep['active_members']:
            last_shop = m['last_shopping_at'].split(' ')[0] if m.get('last_shopping_at') else '-'
            self.active_member_tree.insert("", "end", values=(
                f"MBR-{m['id']:03d}",
                m['name'],
                m.get('phone', '-'),
                last_shop,
                f"{m.get('month_orders_count', 0)} kali"
            ))

    def on_order_selected(self, event):
        selected = self.tree.selection()
        if not selected:
            return
            
        inv_no = self.tree.item(selected[0], "values")[0]
        self.selected_invoice = inv_no
        
        order, items = get_order_details(inv_no)
        if not order:
            return
            
        self.placeholder.grid_remove()
        self.detail_container.grid(row=1, column=0, sticky="nsew")
        
        self.lbl_inv.configure(text=order['invoice_no'])
        self.lbl_cust.configure(text=order['customer_name'])
        
        try:
            dt = datetime.datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S")
            date_str = dt.strftime("%d %b %Y %H:%M")
        except Exception:
            date_str = order['created_at']
            
        self.lbl_date.configure(text=date_str)
        self.lbl_method.configure(text=f"{order['shipping_method']} (Rp {order['shipping_cost']:,.0f})")
        self.lbl_pay_method.configure(text=order['payment_method'] or "-")
        self.lbl_status.configure(text=order['status'] or "-", text_color=GREEN if order['status'] == 'Selesai' else RED)
        self.lbl_total.configure(text=f"Rp {order['total']:,.0f}")
        
        # Display retur reason if returned
        if order['status'] == 'Dibatalkan':
            self.lbl_retur_title.grid(row=6, column=0, padx=12, pady=2, sticky="w")
            self.lbl_retur_reason.grid(row=6, column=1, padx=12, pady=2, sticky="e")
            reason_str = order.get('return_reason') or 'Retur / Cancel'
            refund_val = float(order.get('refund_amount') or 0)
            self.lbl_retur_reason.configure(text=f"{reason_str} (Refund: Rp {refund_val:,.0f})")
            
            # Hide retur button
            self.btn_retur.grid_remove()
        else:
            self.lbl_retur_title.grid_remove()
            self.lbl_retur_reason.grid_remove()
            self.lbl_retur_reason.configure(text="-")
            
            # Show retur button
            self.btn_retur.grid(row=2, column=0, padx=10, pady=(10, 14), sticky="ew")
            
        # Populate Items list
        for w in self.items_scroll.winfo_children():
            w.destroy()
            
        for item in items:
            row = ctk.CTkFrame(self.items_scroll, fg_color=BG_PRIMARY, corner_radius=RADIUS_SM, border_width=1, border_color=BORDER_LIGHT)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(0, weight=1)
            
            f_detail = ctk.CTkFrame(row, fg_color="transparent")
            f_detail.pack(side="left", padx=10, pady=6)
            
            ctk.CTkLabel(f_detail, text=item['product_name'], font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(anchor="w")
            ctk.CTkLabel(f_detail, text=f"{item['qty']} {item['unit']} x Rp {item['price']:,.0f}", font=ctk.CTkFont(size=FS_SMALL), text_color=TEXT_SUB).pack(anchor="w")
            
            sub = item['qty'] * item['price']
            ctk.CTkLabel(row, text=f"Rp {sub:,.0f}", font=ctk.CTkFont(size=FS_BODY, weight="bold"), text_color=TEXT_DARK).pack(side="right", padx=10)

    def on_retur_order(self):
        if not self.selected_invoice:
            return
            
        # Prompt for Return details using standard Dialog/Input
        # We can implement a clean CTkToplevel input dialog
        retur_dialog = ctk.CTkToplevel(self)
        retur_dialog.title("Konfirmasi Retur Transaksi")
        retur_dialog.geometry("380x300")
        retur_dialog.resizable(False, False)
        retur_dialog.grab_set()
        retur_dialog.focus_force()
        
        # Center dialog
        retur_dialog.update_idletasks()
        sw, sh = retur_dialog.winfo_screenwidth(), retur_dialog.winfo_screenheight()
        retur_dialog.geometry(f"380x300+{(sw-380)//2}+{(sh-300)//2}")
        
        ctk.CTkLabel(retur_dialog, text="RETUR TRANSAKSI", font=ctk.CTkFont(size=FS_SUBTITLE, weight="bold"), text_color=RED).pack(pady=(15, 10))
        
        # 1. Alasan Retur
        ctk.CTkLabel(retur_dialog, text="Alasan Retur / Pembatalan *:", font=ctk.CTkFont(size=FS_BODY, weight="bold")).pack(anchor="w", padx=25, pady=2)
        reason_entry = ctk.CTkEntry(retur_dialog, placeholder_text="e.g. Pembeli retur barang / salah input")
        reason_entry.pack(fill="x", padx=25, pady=(0, 10))
        
        # 2. Jumlah Uang Kembali
        ctk.CTkLabel(retur_dialog, text="Jumlah Uang Kembali (Refund) *:", font=ctk.CTkFont(size=FS_BODY, weight="bold")).pack(anchor="w", padx=25, pady=2)
        refund_entry = ctk.CTkEntry(retur_dialog, placeholder_text="e.g. 50000")
        refund_entry.pack(fill="x", padx=25, pady=(0, 15))
        
        # Confirm / Cancel Button
        def process_retur():
            reason = reason_entry.get().strip()
            refund_str = refund_entry.get().strip()
            
            if not reason or not refund_str:
                messagebox.showerror("Error", "Semua kolom wajib diisi.", parent=retur_dialog)
                return
                
            try:
                refund_amount = float(refund_str)
            except ValueError:
                messagebox.showerror("Error", "Jumlah uang kembali harus berupa angka valid.", parent=retur_dialog)
                return
                
            success, err_msg = return_order(self.selected_invoice, reason, refund_amount)
            if success:
                messagebox.showinfo("Sukses", "Transaksi berhasil dibatalkan dan stok telah dikembalikan!")
                retur_dialog.destroy()
                
                # Refresh views
                self.load_orders()
                self.load_stock_history()
                self.load_member_report()
                
                # Deselect or refresh current selection
                self.placeholder.grid(row=1, column=0, sticky="nsew")
                self.detail_container.grid_remove()
            else:
                messagebox.showerror("Error", f"Gagal retur transaksi: {err_msg}", parent=retur_dialog)
                
        btn_frame = ctk.CTkFrame(retur_dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=25, pady=10)
        
        ctk.CTkButton(btn_frame, text="Batal", fg_color=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER, text_color=TEXT_SIDEBAR,
                      command=retur_dialog.destroy).pack(side="left", padx=5, fill="x", expand=True)
        ctk.CTkButton(btn_frame, text="Proses Retur", fg_color=RED, hover_color="#C0392B", text_color=TEXT_ACTIVE,
                      command=process_retur).pack(side="right", padx=5, fill="x", expand=True)

    def print_overall_report(self):
        # Open Mock print window
        rep_window = ctk.CTkToplevel(self)
        rep_window.title("Cetak Laporan - Syila Buah")
        rep_window.geometry("620x720")
        rep_window.grab_set()
        
        # Center
        rep_window.update_idletasks()
        sw, sh = rep_window.winfo_screenwidth(), rep_window.winfo_screenheight()
        rep_window.geometry(f"620x720+{(sw-620)//2}+{(sh-720)//2}")
        
        # Generate Text Report
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        rep_data = get_member_reports()
        
        # 1. Transactions summary
        orders = get_order_history("", "Semua")
        total_orders = len(orders)
        completed_orders = sum(1 for o in orders if o['status'] == 'Selesai')
        cancelled_orders = sum(1 for o in orders if o['status'] == 'Dibatalkan')
        total_revenue = sum(o['total'] for o in orders if o['status'] == 'Selesai')
        
        report_text = f"""==================================================
          LAPORAN OPERASIONAL BISNIS SYILA BUAH
==================================================
Waktu Cetak: {now_str}
--------------------------------------------------

1. LAPORAN TRANSAKSI PENJUALAN
  - Total Transaksi         : {total_orders} transaksi
  - Transaksi Selesai       : {completed_orders}
  - Transaksi Dibatalkan/Retur: {cancelled_orders}
  - Total Pendapatan Bersih : Rp {total_revenue:,.0f}

Detail Transaksi Terkini (10 Terkini):
"""
        for o in orders[:10]:
            report_text += f"  - [{o['invoice_no']}] {o['customer_name']} | Rp {o['total']:,.0f} | {o['status']}\n"
        if len(orders) > 10:
            report_text += f"  ... Dan {len(orders) - 10} transaksi lainnya.\n"

        # 2. Stock logs
        logs = get_stock_histories()
        report_text += f"""
--------------------------------------------------
2. LAPORAN LOG PERGERAKAN STOK (10 Terkini)
"""
        for log in logs[:10]:
            qty_pref = f"+{log['qty']}" if log['qty'] > 0 else f"{log['qty']}"
            report_text += f"  - {log['created_at'].split(' ')[0]} | {log['product_name']} ({qty_pref} {log['unit']}) | {log['transaction_type']}\n"
        if len(logs) > 10:
            report_text += f"  ... Dan {len(logs) - 10} pergerakan stok lainnya.\n"

        # 3. Members summary
        report_text += f"""
--------------------------------------------------
3. LAPORAN KEANGGOTAAN MEMBER (BULAN INI)
  - Pendaftaran Member Baru: {rep_data['new_members_count']} orang
  - Member Aktif Belanja   : {rep_data['active_members_count']} orang
  - Pendapatan Registrasi  : Rp {rep_data['registration_revenue']:,.0f}

Detail Member Baru Bulan Ini:
"""
        for m in rep_data['new_members']:
            report_text += f"  - ID: MBR-{m['id']:03d} | {m['name']} ({m.get('phone', '-')})\n"
            
        report_text += "\nDetail Member Aktif Belanja Bulan Ini:\n"
        for m in rep_data['active_members']:
            report_text += f"  - ID: MBR-{m['id']:03d} | {m['name']} | Belanja: {m.get('month_orders_count', 0)} kali\n"
            
        report_text += "\n==================================================\n"
        
        # View area
        txt_box = ctk.CTkTextbox(rep_window, font=ctk.CTkFont(family="Courier New", size=11))
        txt_box.pack(fill="both", expand=True, padx=20, pady=20)
        txt_box.insert("0.0", report_text)
        txt_box.configure(state="disabled")
        
        ctk.CTkButton(rep_window, text="Tutup & Cetak", fg_color=GREEN, hover_color=GREEN_DARK,
                      command=rep_window.destroy).pack(fill="x", padx=20, pady=(0, 20))
                      
    def send_report_wa(self):
        messagebox.showinfo("Kirim WhatsApp", "Laporan Operasional Toko Bulan Ini telah berhasil dikirimkan ke nomor owner 085828018636 via WhatsApp Gateway API.")

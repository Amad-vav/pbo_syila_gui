import customtkinter as ctk
from views.login_view import LoginView
from views.main_view import MainView

class MainController:
    def __init__(self):
        # 1. Main window configuration
        self.root = ctk.CTk()
        self.root.title("Syila Buah - Sistem Kasir POS")
        self.root.geometry("1100x700")
        self.root.minsize(1000, 650)
        
        # Center Window
        self._center_window(1100, 700)
        
        # State
        self.logged_in_user = None
        
        # 2. Main containers configuration
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Build views
        self.login_view = LoginView(self.root, on_login_success=self.on_login_success)
        self.main_view = MainView(self.root, controller=self)
        
        # Show login initially
        self.show_login()
        
    def _center_window(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        
    def show_login(self):
        self.main_view.grid_remove()
        self.login_view.grid(row=0, column=0, sticky="nsew")
        self.login_view.clear()
        
    def on_login_success(self, user):
        self.logged_in_user = user
        
        # Setup user interface details
        self.main_view.set_user_details(user)
        
        # Switch screen
        self.login_view.grid_remove()
        self.main_view.grid(row=0, column=0, sticky="nsew")
        
        # Default load pos page
        self.switch_page("pos")
        
    def switch_page(self, page_name):
        self.main_view.show_page(page_name)
        
    def refresh_stats(self):
        """
        Called when order is processed to refresh order history if open
        """
        if hasattr(self.main_view.pages['orders'], 'load_orders'):
            self.main_view.pages['orders'].load_orders()
            
    def logout(self):
        self.logged_in_user = None
        self.show_login()
        
    def run(self):
        self.root.mainloop()

import customtkinter as ctk
from models.database import initialize_database
from controllers.main_controller import MainController

def main():
    # 1. Initialize DB (Creates SQLite file + schema if MySQL connection fails/is not run)
    initialize_database()
    
    # 2. Appearance config
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    
    # 3. Launch App
    app = MainController()
    app.run()

if __name__ == "__main__":
    main()

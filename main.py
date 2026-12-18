import customtkinter as ctk

from edubot.window import EduBot


if __name__ == "__main__":
    # Prottyush, this starts the desktop window when I run this file.
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    EduBot().mainloop()

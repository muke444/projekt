
import customtkinter as ctk
import tkinter as tk
import datetime
import platform
import random
import socket

from pathlib import Path
from PIL import Image, ImageOps

from config import (
    APP_NAME,
    BACKGROUND,
    FOREGROUND,
    ACCENT,
    FONT,
    FONT_SIZE,
    START_FULLSCREEN
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class DedsecTerminal:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_NAME)
        self.root.configure(fg_color=BACKGROUND)
        self.root.geometry("1100x700")
        self.root.minsize(700, 450)

        self.history = []
        self.ghost_mode = False
        self.sound_enabled = True
        self.animation_running = False
        self.startup_sequence = True
        self.effect_canvas = None

        if START_FULLSCREEN:
            self.root.after(300, self.enter_fullscreen)

        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)

        self.create_terminal()

    # FULLSCREEN

    def enter_fullscreen(self):
        self.root.state("zoomed")
        self.root.attributes("-fullscreen", True)

    def toggle_fullscreen(self, event=None):
        current = self.root.attributes("-fullscreen")
        self.root.attributes("-fullscreen", not current)

    def exit_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", False)

    # TERMINAL

    def create_terminal(self):

        self.terminal = ctk.CTkTextbox(
            self.root,
            fg_color=BACKGROUND,
            text_color=FOREGROUND,
            font=(FONT, FONT_SIZE),
            border_width=0,
            wrap="none"
        )

        self.terminal.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(30, 5)
        )

        self.terminal.tag_config("error", foreground="#A00000")
        self.terminal.tag_config("center", justify="center")

        self.input = ctk.CTkEntry(
            self.root,
            placeholder_text="user@dedsec:~$",
            fg_color=BACKGROUND,
            text_color=FOREGROUND,
            border_color=ACCENT,
            font=(FONT, FONT_SIZE),
            height=42,
            insertontime=600,
            insertofftime=400,
            insertwidth=2
        )

        self.input.pack(
            fill="x",
            padx=30,
            pady=(5, 25)
        )

        self.input.bind("<Return>", self.execute)

        self.intro_text = (
            "\nDEDSEC // INITIALIZING\n\n"
            "Loading visual interface...\n"
            "Starting local environment...\n"
            "Preparing terminal...\n\n"
        )

        self.intro_index = 0
        self.input.configure(state="disabled")

        self.root.after(500, self.type_intro)

    # STARTUP

    def type_intro(self):

        if self.intro_index < len(self.intro_text):

            char = self.intro_text[self.intro_index]
            self.terminal.insert("end", char)
            self.terminal.see("end")

            self.intro_index += 1
            self.root.after(22, self.type_intro)

        else:
            self.banner_command(startup=True)

    # OUTPUT

    def write(self, text, tag=None):

        if tag:
            self.terminal.insert("end", text + "\n", tag)
        else:
            self.terminal.insert("end", text + "\n")

        self.terminal.see("end")

    def get_prompt(self):

        if self.ghost_mode:
            return ">"

        return "user@dedsec:~$"

    # SOUND

    def play_sound(self):

        if not self.sound_enabled:
            return

        try:
            import winsound
            winsound.Beep(650, 90)
            winsound.Beep(900, 100)

        except Exception:
            try:
                self.root.bell()
            except Exception:
                pass

    def sound_command(self):

        self.sound_enabled = not self.sound_enabled
        state = "ENABLED" if self.sound_enabled else "DISABLED"
        self.write(f"\nSOUND: {state}")

    # ANIMATION CONTROL

    def finish_animation(self):

        if self.effect_canvas is not None:
            self.effect_canvas.destroy()
            self.effect_canvas = None

        self.animation_running = False
        self.input.configure(state="normal")

        if self.startup_sequence:
            self.startup_sequence = False
            self.play_sound()
            self.menu_command()

        self.input.focus_set()

    def create_effect_canvas(self):

        self.root.update_idletasks()

        width = self.terminal.winfo_width()
        height = self.terminal.winfo_height()

        self.effect_canvas = tk.Canvas(
            self.root,
            bg="#050505",
            highlightthickness=0,
            bd=0
        )

        self.effect_canvas.place(
            x=self.terminal.winfo_x(),
            y=self.terminal.winfo_y(),
            width=width,
            height=height
        )

        # Wichtig: Die Canvas-Geometrie sofort aktualisieren.
        self.root.update_idletasks()

        return self.effect_canvas

    # BANNER

    def banner_command(self, startup=False):

        image_path = (
            Path(__file__).parent
            / "assets"
            / "images"
            / "dedsec.png"
        )

        self.animation_running = True
        self.startup_sequence = startup
        self.input.configure(state="disabled")

        try:

            image = Image.open(image_path).convert("L")
            image = ImageOps.autocontrast(image)

            width = 76
            height = int(image.height / image.width * width * 0.48)
            height = min(height, 38)

            image = image.resize((width, height))

            characters = " .:-=+*#%@"
            pixels = list(image.getdata())

            lines = []

            for y in range(height):

                line = ""

                for x in range(width):

                    pixel = pixels[y * width + x]
                    index = int(pixel / 256 * len(characters))
                    line += characters[index]

                lines.append(line)

            lines.extend([
                "",
                "fcksociety",
                "DEDSEC // ELLIOT",
                "INDEPENDENT TERMINAL ENVIRONMENT",
                "ELLIOT EDITION // 01",
                ""
            ])

            self.show_banner_frame(lines, 0)

        except FileNotFoundError:

            self.write("ERROR: DEDSEC IMAGE NOT FOUND.", "error")
            self.write("Expected: assets/images/dedsec.png")
            self.finish_animation()

        except Exception as error:

            self.write(f"BANNER ERROR: {error}", "error")
            self.finish_animation()

    def show_banner_frame(self, lines, index):

        if index >= len(lines):
            self.finish_animation()
            return

        self.write(lines[index], "center")

        self.root.after(
            18,
            lambda: self.show_banner_frame(lines, index + 1)
        )

    # MENU

    def menu_command(self):

        self.write(
            "\n"
            "================================================\n"
            "                 DEDSEC // MENU\n"
            "================================================\n\n"
            "  [01] SYSTEM       sysinfo\n"
            "  [02] STATUS       status\n"
            "  [03] MATRIX       matrix\n"
            "  [04] GLITCH       glitch\n"
            "  [05] BANNER       banner\n"
            "  [06] BOOT         boot\n"
            "  [07] FSOCIETY     fsociety\n"
            "  [08] MANIFEST     manifest\n"
            "  [09] NETSCAN      netscan\n\n"
            "  Type 'help' for all commands.\n"
            "================================================\n"
        )

    # HELP

    def help_command(self):

        self.write(
            "\nAVAILABLE COMMANDS:\n\n"
            "help       Show available commands\n"
            "menu       Display DEDSEC menu\n"
            "whoami     Show username\n"
            "date       Display date and time\n"
            "sysinfo    Show system information\n"
            "netscan    Show local network information\n"
            "status     Show terminal status\n"
            "matrix     Start digital rain\n"
            "banner     Display DEDSEC logo\n"
            "boot       Start boot sequence\n"
            "glitch     Start glitch animation\n"
            "fsociety   Display DEDSEC message\n"
            "ghost      Toggle minimal prompt\n"
            "manifest   Show project information\n"
            "sound      Toggle sound effects\n"
            "about      About DEDSEC\n"
            "clear      Clear terminal\n"
            "exit       Close terminal\n"
        )

    # BASIC COMMANDS

    def whoami_command(self):
        self.write("dedsec_user")

    def date_command(self):
        self.write(str(datetime.datetime.now()))

    def sysinfo_command(self):

        self.write(
            "\nSYSTEM INFORMATION\n\n"
            f"OS: {platform.system()}\n"
            f"VERSION: {platform.version()}\n"
            f"HOST: {platform.node()}\n"
            f"PROCESSOR: {platform.processor()}\n"
        )

    def netscan_command(self):

        self.write("\n==============================================")
        self.write("             DEDSEC // NETSCAN v1.0")
        self.write("==============================================")
        self.write("MODE: LOCAL INFORMATION ONLY\n")

        try:
            hostname = socket.gethostname()
            self.write(f"HOSTNAME: {hostname}")

            # Resolve addresses assigned to this computer's hostname.
            address_info = socket.getaddrinfo(hostname, None, socket.AF_INET)
            local_addresses = sorted({
                item[4][0]
                for item in address_info
                if not item[4][0].startswith("127.")
            })

            if local_addresses:
                self.write("LOCAL IPv4 ADDRESSES:")
                for address in local_addresses:
                    self.write(f"  - {address}")
            else:
                self.write("LOCAL IPv4 ADDRESSES: NOT FOUND")

            self.write("\nNETWORK INTERFACES:")
            try:
                interfaces = socket.if_nameindex()
                if interfaces:
                    for _, interface_name in interfaces:
                        self.write(f"  - {interface_name}")
                else:
                    self.write("  No interface names returned.")
            except (AttributeError, OSError):
                self.write("  Interface listing is not supported here.")

            self.write("\nDEFAULT GATEWAY: NOT READ")
            self.write("This version does not inspect the router or other devices.")
            self.write("\nSCAN STATUS: LOCAL INFORMATION COLLECTED")

        except OSError as error:
            self.write(f"NETSCAN ERROR: {error}", "error")

        self.write("==============================================")

    def status_command(self):

        self.write(
            "\nDEDSEC STATUS\n\n"
            "TERMINAL: ONLINE\n"
            "INTERFACE: ACTIVE\n"
            "SECURITY: ENABLED\n"
            f"GHOST MODE: {'ACTIVE' if self.ghost_mode else 'INACTIVE'}\n"
            f"SOUND: {'ON' if self.sound_enabled else 'OFF'}"
        )

    # MATRIX DIGITAL RAIN

    def matrix_command(self):

        self.animation_running = True
        self.input.configure(state="disabled")

        self.write("\nINITIALIZING DIGITAL RAIN...")

        self.create_effect_canvas()

        # Tatsächliche Größe des Terminalbereichs verwenden.
        width = self.terminal.winfo_width()
        height = self.terminal.winfo_height()

        # Mehr Spalten über die gesamte Breite.
        column_count = max(10, width // 17)

        self.matrix_columns = []

        for i in range(column_count):

            self.matrix_columns.append({
                "x": i * (width / column_count) + 5,
                "y": random.randint(-height, height),
                "speed": random.randint(5, 13),
                "length": random.randint(5, 12)
            })

        self.matrix_frames = 0

        self.run_matrix()

    def run_matrix(self):

        if self.effect_canvas is None:
            return

        if self.matrix_frames >= 160:

            self.write("\nDIGITAL RAIN COMPLETE.")
            self.finish_animation()
            return

        canvas = self.effect_canvas

        width = self.terminal.winfo_width()
        height = self.terminal.winfo_height()

        canvas.delete("all")

        shades = [
            "#FFFFFF",
            "#DDDDDD",
            "#AAAAAA",
            "#777777"
        ]

        for column in self.matrix_columns:

            x = column["x"]
            head_y = column["y"]
            length = column["length"]

            for i in range(length):

                y = head_y - i * 18

                if 0 <= y <= height:

                    symbol = random.choice(["0", "1"])

                    shade_index = min(
                        i // 3,
                        len(shades) - 1
                    )

                    canvas.create_text(
                        x,
                        y,
                        text=symbol,
                        fill=shades[shade_index],
                        font=(FONT, FONT_SIZE)
                    )

            column["y"] += column["speed"]

            if column["y"] > height + length * 18:

                column["y"] = random.randint(-200, -20)
                column["speed"] = random.randint(5, 13)

        self.matrix_frames += 1

        self.root.after(45, self.run_matrix)

    # GLITCH

    def glitch_command(self):

        self.animation_running = True
        self.input.configure(state="disabled")

        self.write("\nINITIALIZING GLITCH EFFECT...")

        self.create_effect_canvas()

        self.glitch_frames = 0
        self.run_glitch()

    def run_glitch(self):

        if self.effect_canvas is None:
            return

        if self.glitch_frames >= 18:

            self.write("\nGLITCH SIMULATION COMPLETE.")
            self.finish_animation()
            return

        canvas = self.effect_canvas

        width = self.terminal.winfo_width()
        height = self.terminal.winfo_height()

        canvas.delete("all")

        center_x = width // 2
        center_y = height // 2

        offset = random.randint(-18, 18)

        canvas.create_text(
            center_x + offset,
            center_y,
            text="D E D S E C",
            fill="#FFFFFF",
            font=(FONT, 32, "bold")
        )

        canvas.create_text(
            center_x - offset,
            center_y + 45,
            text="fcksociety",
            fill="#AAAAAA",
            font=(FONT, 16)
        )

        for _ in range(9):

            y = random.randint(0, max(1, height))
            x1 = random.randint(0, max(1, width // 2))
            x2 = random.randint(width // 2, max(width // 2 + 1, width))

            canvas.create_line(
                x1,
                y,
                x2,
                y,
                fill=random.choice([
                    "#FFFFFF",
                    "#AAAAAA",
                    "#555555"
                ]),
                width=random.randint(1, 3)
            )

        for _ in range(12):

            x = random.randint(0, max(1, width))
            y = random.randint(0, max(1, height))

            text = "".join(
                random.choice("01#%!?")
                for _ in range(8)
            )

            canvas.create_text(
                x,
                y,
                text=text,
                fill="#AAAAAA",
                font=(FONT, 10)
            )

        self.glitch_frames += 1
        self.root.after(75, self.run_glitch)

    # BOOT

    def boot_command(self):

        self.animation_running = True
        self.input.configure(state="disabled")

        self.boot_lines = [
            "[BOOT] Initializing DEDSEC...",
            "[BOOT] Loading interface...",
            "[BOOT] Checking local components...",
            "[BOOT] Preparing environment...",
            "[BOOT] Starting terminal...",
            "[BOOT] All components ready.",
            "",
            "DEDSEC // SYSTEM ONLINE"
        ]

        self.boot_index = 0
        self.run_boot()

    def run_boot(self):

        if self.boot_index >= len(self.boot_lines):

            self.finish_animation()
            self.play_sound()
            return

        self.write(self.boot_lines[self.boot_index])

        self.boot_index += 1
        self.root.after(350, self.run_boot)

    # FSOCIETY

    def fsociety_command(self):

        self.write(
            "\n"
            "        fcksociety\n\n"
            "WE ARE DEDSEC.\n"
            "QUESTION EVERYTHING.\n"
            "THINK INDEPENDENTLY.\n"
        )

    # GHOST MODE

    def ghost_command(self):

        self.ghost_mode = not self.ghost_mode

        if self.ghost_mode:

            self.write("\nGHOST MODE: ENABLED")
            self.write("Minimal prompt activated.")

        else:

            self.write("\nGHOST MODE: DISABLED")
            self.write("Standard prompt restored.")

    # MANIFEST

    def manifest_command(self):

        self.write(
            "\nPROJECT MANIFEST\n\n"
            "NAME: DEDSEC // ELLIOT\n"
            "VERSION: 2.0\n"
            "TYPE: LOCAL TERMINAL SIMULATION\n"
            "INTERFACE: CUSTOMTKINTER\n"
            "LANGUAGE: PYTHON\n"
            "STATUS: ACTIVE\n"
        )

    # ABOUT

    def about_command(self):

        self.write(
            "\nDEDSEC // ELLIOT EDITION\n"
            "VERSION: 2.0\n"
            "PROJECT: INDEPENDENT\n"
            "INSPIRED BY MR. ROBOT\n"
        )

    # COMMAND EXECUTION

    def execute(self, event=None):

        if self.animation_running:
            return

        command = self.input.get().strip().lower()
        self.input.delete(0, "end")

        if not command:
            return

        self.history.append(command)

        self.write(f"{self.get_prompt()} {command}")

        commands = {
            "help": self.help_command,
            "menu": self.menu_command,
            "whoami": self.whoami_command,
            "date": self.date_command,
            "sysinfo": self.sysinfo_command,
            "netscan": self.netscan_command,
            "status": self.status_command,
            "matrix": self.matrix_command,
            "banner": self.banner_command,
            "boot": self.boot_command,
            "glitch": self.glitch_command,
            "fsociety": self.fsociety_command,
            "ghost": self.ghost_command,
            "manifest": self.manifest_command,
            "sound": self.sound_command,
            "about": self.about_command,
        }

        if command == "clear":

            self.terminal.delete("1.0", "end")

        elif command in ("exit", "shutdown"):

            self.root.destroy()
            return

        elif command in commands:

            commands[command]()

        else:

            self.write(
                "Command not found.\n"
                "Type 'help' for available commands.",
                "error"
            )

        if not self.animation_running:

            self.write("")
            self.input.focus_set()


# START APPLICATION

if __name__ == "__main__":

    root = ctk.CTk()
    app = DedsecTerminal(root)
    root.mainloop()

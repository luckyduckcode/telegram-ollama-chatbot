"""
Telegram Ollama Chatbot GUI Controller - Desktop Application
Simple interface to start/stop Telegram Ollama Chatbot with status monitoring
"""

# Debug logging at the very top
import datetime
try:
    with open("gui_debug.log", "a") as f:
        f.write(f"{datetime.datetime.now()}: Starting script\n")
except:
    pass

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import time
import os
import sys
import json
import requests
from datetime import datetime
from pathlib import Path

class TelegramOllamaChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Telegram Ollama Chatbot Controller")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Bot process and status
        self.bot_process = None
        self.bot_running = False
        self.monitoring_thread = None
        self.stop_monitoring = False
        
        # Configure icon and styling
        self.setup_window()
        
        # Create GUI elements
        self.create_widgets()
        
        # Start status monitoring
        self.start_monitoring()
        
    def setup_window(self):
        """Setup window appearance and icon"""
        try:
            # Set window icon (if available)
            icon_path = "assets/bot_icon.ico"
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
            
        # Configure styles
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#ffffff',
            'success': '#4CAF50',
            'error': '#f44336',
            'warning': '#ff9800',
            'info': '#2196F3'
        }
        
        # Set background color
        self.root.configure(bg=self.colors['bg'])
        
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Main title
        title_frame = tk.Frame(self.root, bg=self.colors['bg'])
        title_frame.pack(pady=10)
        
        title_label = tk.Label(
            title_frame, 
            text="🤖 Telegram Ollama Chatbot Controller", 
            font=('Arial', 20, 'bold'),
            bg=self.colors['bg'], 
            fg=self.colors['fg']
        )
        title_label.pack()
        
        # Status frame
        status_frame = tk.LabelFrame(
            self.root, 
            text="System Status", 
            font=('Arial', 12, 'bold'),
            bg=self.colors['bg'], 
            fg=self.colors['fg'],
            relief='groove',
            bd=2
        )
        status_frame.pack(pady=10, padx=20, fill='x')
        
        # Bot status
        self.bot_status_label = tk.Label(
            status_frame,
            text="🔴 Bot: Offline",
            font=('Arial', 12),
            bg=self.colors['bg'],
            fg=self.colors['error']
        )
        self.bot_status_label.pack(pady=5)
        
        # Ollama status
        self.ollama_status_label = tk.Label(
            status_frame,
            text="❓ Ollama: Checking...",
            font=('Arial', 12),
            bg=self.colors['bg'],
            fg=self.colors['warning']
        )
        self.ollama_status_label.pack(pady=5)
        
        # Security status
        self.security_status_label = tk.Label(
            status_frame,
            text="🛡️ Security: Ready",
            font=('Arial', 12),
            bg=self.colors['bg'],
            fg=self.colors['success']
        )
        self.security_status_label.pack(pady=5)
        
        # Control frame
        control_frame = tk.LabelFrame(
            self.root,
            text="Bot Control",
            font=('Arial', 12, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            relief='groove',
            bd=2
        )
        control_frame.pack(pady=10, padx=20, fill='x')
        
        # Control buttons frame
        buttons_frame = tk.Frame(control_frame, bg=self.colors['bg'])
        buttons_frame.pack(pady=10)
        
        # Start/Stop button
        self.control_button = tk.Button(
            buttons_frame,
            text="🟢 START BOT",
            font=('Arial', 14, 'bold'),
            bg=self.colors['success'],
            fg='white',
            relief='raised',
            bd=3,
            padx=20,
            pady=10,
            command=self.toggle_bot
        )
        self.control_button.pack(side='left', padx=10)
        
        # Restart button
        self.restart_button = tk.Button(
            buttons_frame,
            text="🔄 RESTART",
            font=('Arial', 12, 'bold'),
            bg=self.colors['warning'],
            fg='white',
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            command=self.restart_bot,
            state='disabled'
        )
        self.restart_button.pack(side='left', padx=10)
        
        # Settings button
        self.settings_button = tk.Button(
            buttons_frame,
            text="⚙️ SETTINGS",
            font=('Arial', 12),
            bg=self.colors['info'],
            fg='white',
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            command=self.show_settings
        )
        self.settings_button.pack(side='left', padx=10)
        
        # Log frame
        log_frame = tk.LabelFrame(
            self.root,
            text="Bot Log Output",
            font=('Arial', 12, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            relief='groove',
            bd=2
        )
        log_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=12,
            font=('Consolas', 10),
            bg='#1e1e1e',
            fg='#ffffff',
            insertbackground='white',
            wrap='word'
        )
        self.log_text.pack(pady=10, padx=10, fill='both', expand=True)
        
        # Log control buttons
        log_buttons_frame = tk.Frame(log_frame, bg=self.colors['bg'])
        log_buttons_frame.pack(pady=5)
        
        clear_log_button = tk.Button(
            log_buttons_frame,
            text="Clear Log",
            command=self.clear_log,
            bg='#555555',
            fg='white'
        )
        clear_log_button.pack(side='left', padx=5)
        
        save_log_button = tk.Button(
            log_buttons_frame,
            text="Save Log",
            command=self.save_log,
            bg='#555555',
            fg='white'
        )
        save_log_button.pack(side='left', padx=5)
        
        # Bottom status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready to start Telegram Ollama Chatbot",
            font=('Arial', 10),
            bg='#404040',
            fg='white',
            relief='sunken',
            anchor='w',
            padx=10
        )
        self.status_bar.pack(side='bottom', fill='x')
        
        # Initial log message
        self.log_message("Telegram Ollama Chatbot Controller started", "INFO")
        
    def log_message(self, message, level="INFO"):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color coding for different log levels
        color_map = {
            "INFO": "#ffffff",
            "SUCCESS": "#4CAF50", 
            "ERROR": "#f44336",
            "WARNING": "#ff9800",
            "DEBUG": "#9E9E9E"
        }
        
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        self.log_text.insert('end', log_entry)
        
        # Color the last line
        line_start = self.log_text.index('end-2c linestart')
        line_end = self.log_text.index('end-1c')
        
        tag_name = f"{level}_{timestamp}"
        self.log_text.tag_add(tag_name, line_start, line_end)
        self.log_text.tag_config(tag_name, foreground=color_map.get(level, "#ffffff"))
        
        # Auto-scroll to bottom
        self.log_text.see('end')
        
        # Update status bar
        self.status_bar.config(text=f"Last: {message}")
        
        # Keep log size manageable
        lines = int(self.log_text.index('end-1c').split('.')[0])
        if lines > 1000:
            # Remove first 100 lines
            self.log_text.delete('1.0', '101.0')
    
    def check_ollama_status(self):
        """Check if Ollama service is running"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=3)
            if response.status_code == 200:
                return True
        except:
            pass
        return False
        
    def check_security_status(self):
        """Check if security files are present"""
        security_file = Path("security/authorized_users.json")
        return security_file.exists()
        
    def update_status_display(self):
        """Update status indicators"""
        # Check Ollama
        if self.check_ollama_status():
            self.ollama_status_label.config(
                text="🟢 Ollama: Online",
                fg=self.colors['success']
            )
        else:
            self.ollama_status_label.config(
                text="🔴 Ollama: Offline",
                fg=self.colors['error']
            )
        
        # Check Security
        if self.check_security_status():
            self.security_status_label.config(
                text="🛡️ Security: Ready",
                fg=self.colors['success']
            )
        else:
            self.security_status_label.config(
                text="⚠️ Security: Not Configured",
                fg=self.colors['warning']
            )
            
        # Update bot status
        if self.bot_running:
            self.bot_status_label.config(
                text="🟢 Bot: Online",
                fg=self.colors['success']
            )
            self.control_button.config(
                text="🔴 STOP BOT",
                bg=self.colors['error']
            )
            self.restart_button.config(state='normal')
        else:
            self.bot_status_label.config(
                text="🔴 Bot: Offline", 
                fg=self.colors['error']
            )
            self.control_button.config(
                text="🟢 START BOT",
                bg=self.colors['success']
            )
            self.restart_button.config(state='disabled')
    
    def toggle_bot(self):
        """Start or stop the bot"""
        if self.bot_running:
            self.stop_bot()
        else:
            self.start_bot()
    
    def start_bot(self):
        """Start Telegram Ollama Chatbot"""
        try:
            self.log_message("Starting Telegram Ollama Chatbot...", "INFO")
            
            # Check prerequisites
            if not self.check_ollama_status():
                self.log_message("ERROR: Ollama service not running! Please start Ollama first.", "ERROR")
                messagebox.showerror("Error", "Ollama service is not running!\n\nPlease start Ollama with: ollama serve")
                return
            
            if not self.check_security_status():
                self.log_message("WARNING: Security not configured. Creating default config...", "WARNING")
                
            # Start bot process
            # Resolve bot script relative to this file (EXE/script location)
            base_dir = Path(getattr(sys, 'frozen', False) and sys._MEIPASS or os.path.dirname(os.path.abspath(__file__)))
            bot_script = base_dir / "automation" / "telegram_ollama_chatbot.py"
            if not bot_script.exists():
                self.log_message("ERROR: Bot script not found!", "ERROR")
                messagebox.showerror("Error", f"Telegram Ollama Chatbot script not found!\n\nExpected at: {bot_script}")
                return

            # Activate virtual environment and run bot
            # If running as a frozen executable, use the bundled interpreter (sys.executable)
            if getattr(sys, 'frozen', False):
                exe = sys.executable
                # When frozen, sys.executable points to the EXE (the GUI). Launch the
                # same EXE with a special flag so the child runs the bot in headless
                # mode instead of showing the GUI. This avoids starting two GUI windows.
                cmd = f'"{exe}" --run-bot'
            else:
                if os.name == 'nt':  # Windows
                    activate_script = base_dir / "telebotenv" / "Scripts" / "activate"
                    if activate_script.exists():
                        cmd = f"cmd /c \"{activate_script} && python {bot_script}\""
                    else:
                        cmd = f"python {bot_script}"
                else:  # Unix/Linux
                    cmd = f"python {bot_script}"
            
            self.bot_process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                bufsize=1,
                env=dict(os.environ, PYTHONIOENCODING='utf-8')
            )
            
            self.bot_running = True
            self.log_message("Telegram Ollama Chatbot started successfully!", "SUCCESS")
            
            # Start output monitoring thread
            self.start_output_monitoring()
            
        except Exception as e:
            self.log_message(f"Failed to start bot: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"Failed to start Telegram Ollama Chatbot:\n{str(e)}")
            
    def stop_bot(self):
        """Stop Telegram Ollama Chatbot"""
        try:
            self.log_message("Stopping Telegram Ollama Chatbot...", "INFO")
            
            if self.bot_process:
                self.bot_process.terminate()
                
                # Wait for process to terminate
                try:
                    self.bot_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.log_message("Force killing bot process...", "WARNING")
                    self.bot_process.kill()
                    self.bot_process.wait()
                
                self.bot_process = None
            
            self.bot_running = False
            self.log_message("Telegram Ollama Chatbot stopped", "INFO")
            
        except Exception as e:
            self.log_message(f"Error stopping bot: {str(e)}", "ERROR")
            
    def restart_bot(self):
        """Restart Telegram Ollama Chatbot"""
        self.log_message("Restarting Telegram Ollama Chatbot...", "INFO")
        self.stop_bot()
        time.sleep(2)  # Give it a moment
        self.start_bot()
        
    def start_output_monitoring(self):
        """Start monitoring bot output in separate thread"""
        if self.bot_process:
            monitor_thread = threading.Thread(target=self.monitor_bot_output, daemon=True)
            monitor_thread.start()
            
    def monitor_bot_output(self):
        """Monitor bot process output"""
        if not self.bot_process:
            return
            
        while self.bot_process and self.bot_process.poll() is None:
            try:
                line = self.bot_process.stdout.readline()
                if line:
                    line = line.strip()
                    if line:
                        # Determine log level based on content
                        if "ERROR" in line or "❌" in line:
                            level = "ERROR"
                        elif "WARNING" in line or "⚠️" in line:
                            level = "WARNING"
                        elif "✅" in line or "SUCCESS" in line:
                            level = "SUCCESS"
                        else:
                            level = "INFO"
                            
                        # Schedule GUI update on main thread
                        self.root.after(0, lambda l=line, lv=level: self.log_message(l, lv))
                        
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Output monitoring error: {str(e)}", "ERROR"))
                break
        
        # Process ended
        if self.bot_running:
            self.bot_running = False
            self.root.after(0, lambda: self.log_message("Bot process ended", "WARNING"))
    
    def start_monitoring(self):
        """Start status monitoring thread"""
        def monitor():
            while not self.stop_monitoring:
                self.root.after(0, self.update_status_display)
                time.sleep(2)  # Update every 2 seconds
                
        self.monitoring_thread = threading.Thread(target=monitor, daemon=True)
        self.monitoring_thread.start()
        
    def show_settings(self):
        """Show settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Telegram Ollama Chatbot Settings")
        settings_window.geometry("400x300")
        settings_window.configure(bg=self.colors['bg'])
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Settings content
        tk.Label(
            settings_window,
            text="⚙️ Bot Settings",
            font=('Arial', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        ).pack(pady=20)
        
        # Admin username setting
        admin_frame = tk.Frame(settings_window, bg=self.colors['bg'])
        admin_frame.pack(pady=10, padx=20, fill='x')
        
        tk.Label(
            admin_frame,
            text="Admin Username:",
            font=('Arial', 12),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        ).pack(anchor='w')
        
        admin_entry = tk.Entry(
            admin_frame,
            font=('Arial', 12),
            width=30
        )
        admin_entry.insert(0, "your_admin_username")
        admin_entry.pack(fill='x', pady=5)
        
        # Buttons
        button_frame = tk.Frame(settings_window, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Save Settings",
            bg=self.colors['success'],
            fg='white',
            padx=20,
            command=lambda: self.save_settings(settings_window, admin_entry.get())
        ).pack(side='left', padx=10)
        
        tk.Button(
            button_frame,
            text="Cancel",
            bg=self.colors['error'],
            fg='white',
            padx=20,
            command=settings_window.destroy
        ).pack(side='left', padx=10)
        
    def save_settings(self, window, admin_username):
        """Save settings to file"""
        try:
            # Update admin username in config
            auth_file = Path("security/authorized_users.json")
            if auth_file.exists():
                with open(auth_file, 'r') as f:
                    config = json.load(f)
                config['admin_username'] = admin_username
                with open(auth_file, 'w') as f:
                    json.dump(config, f, indent=2)
                
            self.log_message(f"Settings saved - Admin: @{admin_username}", "SUCCESS")
            window.destroy()
            
        except Exception as e:
            self.log_message(f"Error saving settings: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"Failed to save settings:\n{str(e)}")
    
    def clear_log(self):
        """Clear the log display"""
        self.log_text.delete('1.0', 'end')
        self.log_message("Log cleared", "INFO")
        
    def save_log(self):
        """Save log to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = f"gui_logs/telegram_ollama_chatbot_log_{timestamp}.txt"
            
            os.makedirs("gui_logs", exist_ok=True)
            
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write("Telegram Ollama Chatbot GUI Log\n")
                f.write(f"Generated: {datetime.now()}\n")
                f.write("=" * 50 + "\n\n")
                f.write(self.log_text.get('1.0', 'end'))
                
            self.log_message(f"Log saved to {log_file}", "SUCCESS")
            messagebox.showinfo("Success", f"Log saved to:\n{log_file}")
            
        except Exception as e:
            self.log_message(f"Error saving log: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"Failed to save log:\n{str(e)}")
    
    def on_closing(self):
        """Handle window closing"""
        if self.bot_running:
            if messagebox.askokcancel("Quit", "Bot is still running. Stop bot and quit?"):
                self.stop_bot()
                self.stop_monitoring = True
                self.root.destroy()
        else:
            self.stop_monitoring = True
            self.root.destroy()

def main():
    """Main function to run the GUI"""
    # Debug logging
    try:
        with open("gui_debug.log", "a") as f:
            f.write(f"{datetime.now()}: Starting GUI main()\n")
            f.write(f"frozen: {getattr(sys, 'frozen', False)}\n")
            f.write(f"_MEIPASS: {getattr(sys, '_MEIPASS', 'N/A')}\n")
            f.write(f"cwd: {os.getcwd()}\n")
            f.write(f"__file__: {__file__}\n")
    except Exception as e:
        pass  # Ignore if can't write
    
    # Set TCL/TK library paths for frozen exe
    if getattr(sys, 'frozen', False):
        meipass = sys._MEIPASS
        os.environ['TCL_LIBRARY'] = os.path.join(meipass, '_tcl_data')
        os.environ['TK_LIBRARY'] = os.path.join(meipass, '_tk_data')
        try:
            with open("gui_debug.log", "a") as f:
                f.write(f"Set TCL_LIBRARY to {os.environ['TCL_LIBRARY']}\n")
                f.write(f"Set TK_LIBRARY to {os.environ['TK_LIBRARY']}\n")
        except:
            pass
    
    # Debug message box
    tk.messagebox.showinfo("Debug", "GUI starting")
    
    root = tk.Tk()
    app = TelegramOllamaChatbotGUI(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Start the GUI
    root.mainloop()

def run_bot_headless():
    """Run the bot in headless mode (no GUI). Intended for launching the bundled
    executable with the `--run-bot` flag so the child process runs only the bot.
    """
    # Set UTF-8 encoding for output to handle Unicode characters
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # Resolve project base directory (same method as the GUI)
    if getattr(sys, 'frozen', False):
        # For frozen executable, the base directory is where the exe is located
        exe_dir = Path(sys.executable).parent
        # If we're in a dist/ directory, go up one level to the project root
        if exe_dir.name.lower() == 'dist':
            base_dir = exe_dir.parent
        else:
            base_dir = exe_dir
    else:
        # For development, go up one level from gui/ to project root
        base_dir = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        # Diagnostic marker: started headless runner
        logs_dir = Path("logs")
        logs_dir.mkdir(parents=True, exist_ok=True)
        (logs_dir / "headless_step_1_started.txt").write_text(datetime.now().isoformat())

        # Ensure imports resolve to the project root
        if str(base_dir) not in sys.path:
            sys.path.insert(0, str(base_dir))
        (logs_dir / "headless_step_2_syspath.txt").write_text('\n'.join(sys.path[:5]))

        # Change working directory so relative file access inside the bot works
        try:
            os.chdir(str(base_dir))
            (logs_dir / "headless_step_3_cwd.txt").write_text(os.getcwd())

            # Import and run the bot module
            import importlib
            (logs_dir / "headless_step_4_preimport.txt").write_text(datetime.now().isoformat())
            bot_mod = importlib.import_module('automation.telegram_ollama_chatbot')
            (logs_dir / "headless_step_5_imported.txt").write_text(getattr(bot_mod, '__file__', 'unknown'))

            bot = bot_mod.TelegramOllamaChatbot(bot_mod.BOT_TOKEN)
            (logs_dir / "headless_step_6_initialized.txt").write_text(datetime.now().isoformat())

            # Run the bot (this should block until the bot exits)
            bot.run()
        except Exception as inner_e:
            # Capture any failure during cwd change, import, initialization or run
            import traceback as _tb
            tb = _tb.format_exc()
            try:
                (logs_dir / "headless_exception.txt").write_text(tb)
            except Exception:
                pass
            try:
                (logs_dir / "headless_step_error.txt").write_text(tb)
            except Exception:
                pass
            try:
                (logs_dir / "headless_start_failed.txt").write_text(f"{datetime.now().isoformat()} - {inner_e}\n")
            except Exception:
                pass
            sys.exit(1)

    except Exception as e:
        # Ensure we persist the error so windowed EXE runs can be diagnosed
        import traceback
        tb = traceback.format_exc()
        err_dir = Path("logs")
        err_dir.mkdir(parents=True, exist_ok=True)
        err_file = err_dir / "errors.log"
        with open(err_file, 'a', encoding='utf-8') as f:
            f.write(f"[HEADLESS BOT ERROR] {datetime.now().isoformat()}\n")
            f.write(tb + "\n")
        # Also write a short marker that headless attempted to start and failed
        try:
            (err_dir / "headless_failed.txt").write_text(f"{datetime.now().isoformat()} - {e}\n")
            (err_dir / "headless_step_error.txt").write_text(tb)
        except Exception:
            pass
        sys.exit(1)
    else:
        # Indicate successful headless start for diagnostics
        try:
            logs_dir = Path("logs")
            logs_dir.mkdir(parents=True, exist_ok=True)
            (logs_dir / "headless_started.txt").write_text(datetime.now().isoformat())
            (logs_dir / "headless_step_success.txt").write_text("ran")
        except Exception:
            pass


if __name__ == "__main__":
    # Support launching the same EXE in two modes: GUI (default) or headless bot
    if '--run-bot' in sys.argv:
        run_bot_headless()
    else:
        main()
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sys
import io
import re

class CodeEditor(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Meowcode Code Editor")
        self.geometry("900x650")
        # Gothic/emo/cute color palette
        self.bg_main = "#18141a"  # dark gothic
        self.bg_toolbar = "#2c2233"  # toolbar
        self.bg_text = "#23202b"  # text area
        self.fg_text = "#e9d7ff"  # pastel purple
        self.accent = "#ff79c6"  # pink accent
        self.accent2 = "#8be9fd"  # blue accent
        self.cute = "#f1fa8c"  # yellow accent
        self.configure(bg=self.bg_main)

        # Toolbar frame
        toolbar = tk.Frame(self, bg=self.bg_toolbar, height=40)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        # Language selection
        self.language_var = tk.StringVar(value="Python")
        languages = ["Python", "HTML5", "JavaScript", "CSS"]
        lang_label = tk.Label(toolbar, text="Language:", bg=self.bg_toolbar, fg=self.cute, font=("Segoe UI", 10, "bold"))
        lang_label.pack(side=tk.LEFT, padx=(10,2))
        lang_menu = ttk.Combobox(toolbar, textvariable=self.language_var, values=languages, state="readonly", width=10)
        lang_menu.pack(side=tk.LEFT, padx=2)
        lang_menu.bind("<<ComboboxSelected>>", self.update_run_buttons)

        # Run button for Python/JS
        self.run_btn = tk.Button(toolbar, text="Run", command=self.run_code, bg=self.accent, fg=self.bg_main, font=("Segoe UI", 10, "bold"), activebackground=self.accent2)
        self.run_btn.pack(side=tk.LEFT, padx=10)

        # Web Run button for HTML/CSS/JS
        self.web_run_btn = tk.Button(toolbar, text="Web Run", command=self.web_run, bg=self.cute, fg=self.bg_main, font=("Segoe UI", 10, "bold"), activebackground=self.accent2)
        self.web_run_btn.pack(side=tk.LEFT, padx=10)

        # Spacer
        spacer = tk.Label(toolbar, text="", bg=self.bg_toolbar)
        spacer.pack(side=tk.LEFT, expand=True)

        # File buttons
        open_btn = tk.Button(toolbar, text="Open", command=self.open_file, bg=self.accent2, fg=self.bg_main, font=("Segoe UI", 10, "bold"), activebackground=self.cute)
        open_btn.pack(side=tk.RIGHT, padx=5)
        save_btn = tk.Button(toolbar, text="Save", command=self.save_file, bg=self.accent2, fg=self.bg_main, font=("Segoe UI", 10, "bold"), activebackground=self.cute)
        save_btn.pack(side=tk.RIGHT, padx=5)

        # Text area with scrollbars
        text_frame = tk.Frame(self, bg=self.bg_main)
        text_frame.pack(expand=1, fill=tk.BOTH)
        self.text_area = tk.Text(text_frame, wrap="none", font=("Consolas", 13), bg=self.bg_text, fg=self.fg_text, insertbackground=self.accent)
        x_scroll = tk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.text_area.xview)
        y_scroll = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.text_area.yview)
        self.text_area.configure(xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
        self.text_area.grid(row=0, column=0, sticky="nsew")
        x_scroll.grid(row=1, column=0, sticky="ew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        # Status bar
        self.status_var = tk.StringVar()
        status_bar = tk.Label(self, textvariable=self.status_var, anchor="w", bg=self.bg_toolbar, fg=self.cute, font=("Segoe UI", 10))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.set_status("Ready.")

        # Syntax highlighting
        self.text_area.bind("<KeyRelease>", self.on_key_release)
        self.text_area.bind("<<Modified>>", self.on_key_release)
        self.setup_tags()

    def set_status(self, msg):
        self.status_var.set(msg)

    def setup_tags(self):
        # Define tags for syntax highlighting
        self.text_area.tag_configure("keyword", foreground=self.accent, font=("Consolas", 13, "bold"))
        self.text_area.tag_configure("string", foreground=self.cute)
        self.text_area.tag_configure("comment", foreground="#6272a4", font=("Consolas", 13, "italic"))
        self.text_area.tag_configure("number", foreground=self.accent2)
        self.text_area.tag_configure("tag", foreground=self.accent)
        self.text_area.tag_configure("attr", foreground=self.cute)
        self.text_area.tag_configure("js-keyword", foreground=self.accent2, font=("Consolas", 13, "bold"))
        self.text_area.tag_configure("css-prop", foreground=self.accent)
        self.text_area.tag_configure("css-value", foreground=self.cute)

    def on_key_release(self, event=None):
        lang = self.language_var.get()
        code = self.text_area.get("1.0", tk.END)
        self.text_area.tag_remove("keyword", "1.0", tk.END)
        self.text_area.tag_remove("string", "1.0", tk.END)
        self.text_area.tag_remove("comment", "1.0", tk.END)
        self.text_area.tag_remove("number", "1.0", tk.END)
        self.text_area.tag_remove("tag", "1.0", tk.END)
        self.text_area.tag_remove("attr", "1.0", tk.END)
        self.text_area.tag_remove("js-keyword", "1.0", tk.END)
        self.text_area.tag_remove("css-prop", "1.0", tk.END)
        self.text_area.tag_remove("css-value", "1.0", tk.END)
        if lang == "Python":
            self.highlight_python(code)
        elif lang == "HTML5":
            self.highlight_html(code)
        elif lang == "JavaScript":
            self.highlight_js(code)
        elif lang == "CSS":
            self.highlight_css(code)

    def highlight_python(self, code):
        keywords = r"\b(False|class|finally|is|return|None|continue|for|lambda|try|True|def|from|nonlocal|while|and|del|global|not|with|as|elif|if|or|yield|assert|else|import|pass|break|except|in|raise)\b"
        for match in re.finditer(keywords, code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("keyword", start, end)
        for match in re.finditer(r"(#.*)", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("comment", start, end)
        for match in re.finditer(r"(['\"])(?:(?=(\\?))\2.)*?\1", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("string", start, end)
        for match in re.finditer(r"\b\d+\b", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("number", start, end)

    def highlight_html(self, code):
        for match in re.finditer(r"(<\/?[a-zA-Z0-9]+)", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("tag", start, end)
        for match in re.finditer(r"([a-zA-Z-]+)(=)", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.start(2)}c"
            self.text_area.tag_add("attr", start, end)
        for match in re.finditer(r"(['\"])(?:(?=(\\?))\2.)*?\1", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("string", start, end)
        for match in re.finditer(r"<!--.*?-->", code, re.DOTALL):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("comment", start, end)

    def highlight_js(self, code):
        keywords = r"\b(function|return|var|let|const|if|else|for|while|break|continue|switch|case|default|try|catch|finally|throw|new|this|typeof|instanceof|in|of)\b"
        for match in re.finditer(keywords, code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("js-keyword", start, end)
        for match in re.finditer(r"//.*", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("comment", start, end)
        for match in re.finditer(r"(['\"])(?:(?=(\\?))\2.)*?\1", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("string", start, end)
        for match in re.finditer(r"\b\d+\b", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("number", start, end)

    def highlight_css(self, code):
        for match in re.finditer(r"([a-zA-Z-]+)(\s*:)", code):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.start(2)}c"
            self.text_area.tag_add("css-prop", start, end)
        for match in re.finditer(r"(:\s*)([^;]+)", code):
            start = f"1.0+{match.start(2)}c"
            end = f"1.0+{match.end(2)}c"
            self.text_area.tag_add("css-value", start, end)
        for match in re.finditer(r"/\\*.*?\\*/", code, re.DOTALL):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_area.tag_add("comment", start, end)

    def open_file(self):
        filepath = filedialog.askopenfilename()
        if filepath:
            try:
                with open(filepath, "r", encoding="utf-8") as file:
                    content = file.read()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, content)
                self.set_status(f"Opened: {filepath}")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.set_status("Failed to open file.")

    def save_file(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".*")
        if filepath:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(filepath, "w", encoding="utf-8") as file:
                    file.write(content)
                messagebox.showinfo("Saved", f"File saved: {filepath}")
                self.set_status(f"Saved: {filepath}")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.set_status("Failed to save file.")

    def run_code(self):
        lang = self.language_var.get()
        code = self.text_area.get(1.0, tk.END)
        if lang == "Python":
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            sys.stdout = io.StringIO()
            sys.stderr = io.StringIO()
            try:
                exec(code, {})
                output = sys.stdout.getvalue()
                error = sys.stderr.getvalue()
                if error:
                    self.set_status(f"Error: {error.strip()}")
                    messagebox.showerror("Error", error)
                else:
                    self.set_status("Python code executed.")
                    messagebox.showinfo("Output", output if output else "No output.")
            except Exception as e:
                self.set_status(f"Exception: {str(e)}")
                messagebox.showerror("Exception", str(e))
            finally:
                sys.stdout = old_stdout
                sys.stderr = old_stderr
        else:
            self.set_status(f"Run not supported for {lang}.")
            messagebox.showinfo("Run", f"Run is only supported for Python in this version.")

    def web_run(self):
        lang = self.language_var.get()
        code = self.text_area.get(1.0, tk.END)
        if lang in ["HTML5", "JavaScript", "CSS"]:
            try:
                # Create a temporary HTML file to run the code
                with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as temp_file:
                    temp_file.write(code.encode("utf-8"))
                    temp_file_path = temp_file.name
                # Open the temporary file in the default web browser
                webbrowser.open(f"file://{temp_file_path}")
                self.set_status(f"Web Run: {temp_file_path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.set_status("Failed to run web code.")
        else:
            messagebox.showinfo("Web Run", "Web Run is only supported for HTML, CSS, and JavaScript.")

if __name__ == "__main__":
    app = CodeEditor()
    app.mainloop()
"""glyph - preview installed fonts, compare up to four, and keep a list of favourites."""
import json
import os
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

SAMPLE = "The quick brown fox jumps over the lazy dog 0123456789"
MAX_COMPARE = 4


def config_dir(name="glyph"):
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.expanduser("~/.config")
    path = os.path.join(base or os.path.expanduser("~"), name)
    os.makedirs(path, exist_ok=True)
    return path


def load_favourites():
    try:
        with open(os.path.join(config_dir(), "favourites.json")) as fh:
            data = json.load(fh)
        return [str(x) for x in data] if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save_favourites(names):
    with open(os.path.join(config_dir(), "favourites.json"), "w") as fh:
        json.dump(sorted(set(names)), fh, indent=1)


def filter_names(names, needle):
    """Case-insensitive substring filter, keeping order."""
    needle = needle.strip().lower()
    return [n for n in names if needle in n.lower()]


class Glyph:
    def __init__(self, root):
        self.root = root
        root.title("glyph")
        root.geometry("960x620")
        self.families = sorted(set(tkfont.families(root)), key=str.lower)
        self.favourites = load_favourites()
        self.compare = []
        self.filter_var = tk.StringVar()
        self.size_var = tk.IntVar(value=24)
        self.bold = tk.BooleanVar()
        self.italic = tk.BooleanVar()
        self.favs_only = tk.BooleanVar()
        self.build()
        self.refill()
        root.bind("<Control-f>", lambda e: self.filter_entry.focus_set())
        root.bind("<Control-d>", lambda e: self.toggle_favourite())
        root.bind("<Control-Return>", lambda e: self.add_compare())

    def build(self):
        left = ttk.Frame(self.root, padding=6)
        left.pack(side="left", fill="y")
        self.filter_entry = ttk.Entry(left, textvariable=self.filter_var, width=28)
        self.filter_entry.pack(fill="x")
        self.filter_var.trace_add("write", lambda *a: self.refill())
        ttk.Checkbutton(left, text="Favourites only", variable=self.favs_only,
                        command=self.refill).pack(anchor="w")
        frame = ttk.Frame(left)
        frame.pack(fill="y", expand=True)
        self.listbox = tk.Listbox(frame, exportselection=False, width=30)
        scroll = ttk.Scrollbar(frame, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scroll.set)
        self.listbox.pack(side="left", fill="y", expand=True)
        scroll.pack(side="left", fill="y")
        self.listbox.bind("<<ListboxSelect>>", lambda e: self.render())
        ttk.Button(left, text="Toggle favourite (Ctrl+D)", command=self.toggle_favourite).pack(fill="x")
        ttk.Button(left, text="Add to compare (Ctrl+Enter)", command=self.add_compare).pack(fill="x")
        ttk.Button(left, text="Clear compare", command=self.clear_compare).pack(fill="x")

        right = ttk.Frame(self.root, padding=6)
        right.pack(side="left", fill="both", expand=True)
        opts = ttk.Frame(right)
        opts.pack(fill="x")
        ttk.Label(opts, text="Size").pack(side="left")
        ttk.Spinbox(opts, from_=6, to=144, textvariable=self.size_var, width=5,
                    command=self.render).pack(side="left")
        ttk.Checkbutton(opts, text="Bold", variable=self.bold, command=self.render).pack(side="left")
        ttk.Checkbutton(opts, text="Italic", variable=self.italic, command=self.render).pack(side="left")
        self.sample = tk.Text(right, height=3, wrap="word")
        self.sample.insert("1.0", SAMPLE)
        self.sample.pack(fill="x", pady=4)
        self.sample.bind("<KeyRelease>", lambda e: self.render())
        self.size_var.trace_add("write", lambda *a: self.render())
        self.preview = tk.Text(right, wrap="word", state="disabled")
        self.preview.pack(fill="both", expand=True)
        self.status = ttk.Label(right, text="", anchor="w")
        self.status.pack(fill="x")

    def visible(self):
        names = filter_names(self.families, self.filter_var.get())
        if self.favs_only.get():
            names = [n for n in names if n in self.favourites]
        return names

    def refill(self):
        self.shown = self.visible()
        self.listbox.delete(0, "end")
        for name in self.shown:
            self.listbox.insert("end", ("* " if name in self.favourites else "  ") + name)
        self.status_text("%d of %d fonts" % (len(self.shown), len(self.families)))

    def status_text(self, text):
        if hasattr(self, "status"):
            self.status.config(text=text)

    def current(self):
        sel = self.listbox.curselection()
        return self.shown[sel[0]] if sel else None

    def font_for(self, family):
        try:
            size = max(4, min(300, int(self.size_var.get())))
        except (tk.TclError, ValueError):
            size = 24
        return (family, size, "bold" if self.bold.get() else "normal",
                "italic" if self.italic.get() else "roman")

    def render(self):
        names = list(self.compare)
        current = self.current()
        if current and current not in names:
            names.insert(0, current)
        text = self.sample.get("1.0", "end").strip() or SAMPLE
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        for i, name in enumerate(names):
            tag = "f%d" % i
            self.preview.tag_configure(tag, font=self.font_for(name))
            self.preview.insert("end", name + "\n", "label")
            self.preview.insert("end", text + "\n\n", tag)
        self.preview.tag_configure("label", font=("TkDefaultFont", 9), foreground="#666666")
        self.preview.config(state="disabled")

    def add_compare(self):
        name = self.current()
        if name and name not in self.compare:
            if len(self.compare) >= MAX_COMPARE:
                self.status_text("Compare holds up to %d fonts" % MAX_COMPARE)
                return
            self.compare.append(name)
            self.render()
            self.status_text("Comparing: " + ", ".join(self.compare))

    def clear_compare(self):
        self.compare = []
        self.render()

    def toggle_favourite(self):
        name = self.current()
        if not name:
            return
        if name in self.favourites:
            self.favourites.remove(name)
        else:
            self.favourites.append(name)
        save_favourites(self.favourites)
        index = self.listbox.curselection()[0]
        self.refill()
        if index < len(self.shown):
            self.listbox.selection_set(index)


def main():
    root = tk.Tk()
    Glyph(root)
    root.mainloop()


if __name__ == "__main__":
    main()

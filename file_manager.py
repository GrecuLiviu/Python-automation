import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk

class FileManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python File Manager")
        self.geometry("800x500")
        self.current_path = os.path.expanduser("~")
        self.create_widgets()

    def create_widgets(self):
        # Path bar
        path_frame = tk.Frame(self)
        path_frame.pack(fill=tk.X, padx=5, pady=5)
        self.path_var = tk.StringVar(value=self.current_path)
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, width=80)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        go_btn = tk.Button(path_frame, text="Go", command=self.change_dir)
        go_btn.pack(side=tk.LEFT, padx=5)
        browse_btn = tk.Button(path_frame, text="Browse", command=self.browse_dir)
        browse_btn.pack(side=tk.LEFT, padx=5)

        # File list with scrollbar
        tree_frame = tk.Frame(self)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.tree = ttk.Treeview(tree_frame, columns=("name", "type", "size", "date"), show="headings", selectmode="extended")
        self.tree.heading("name", text="Name")
        self.tree.heading("type", text="Type")
        self.tree.heading("size", text="Size (bytes)")
        self.tree.heading("date", text="Modified")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        for col in ("name", "type", "size", "date"):
            self.tree.heading(col, text=col.title(), command=lambda c=col: self.sort_by_column(c, False))
        scrollbar = tk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(btn_frame, text="Copy", command=self.copy_to_clipboard).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Paste", command=self.paste_items).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Move", command=self.move_item).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Rename", command=self.rename_item).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Delete", command=self.delete_item).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="New Folder", command=self.create_folder).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Refresh", command=self.refresh).pack(side=tk.LEFT, padx=2)
    def copy_to_clipboard(self):
        src_items = self.get_selected_items()
        if not src_items:
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(src_items))
        self.copied_items = src_items
        messagebox.showinfo("Copied", f"Copied {len(src_items)} item(s) to clipboard.")

    def paste_items(self):
        if not hasattr(self, 'copied_items') or not self.copied_items:
            messagebox.showinfo("Paste", "Clipboard is empty.")
            return
        errors = []
        for src in self.copied_items:
            dst = os.path.join(self.current_path, os.path.basename(src))
            try:
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
            except Exception as e:
                errors.append(str(e))
        self.load_files()
        if errors:
            messagebox.showerror("Paste Errors", "\n".join(errors))

    def refresh(self):
        self.load_files()

    def human_readable_size(self, size, decimal_places=2):
        if size == "-":
            return size
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.{decimal_places}f} {unit}"
            size /= 1024.0
        return f"{size:.{decimal_places}f} PB"

        def refresh(self):
            self.load_files()
    def browse_dir(self):
        selected_dir = filedialog.askdirectory(title="Select directory")
        if selected_dir:
            self.current_path = selected_dir
            self.path_var.set(self.current_path)
            self.load_files()

    def load_files(self):
        self.tree.delete(*self.tree.get_children())
        try:
            items = os.listdir(self.current_path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        rows = []
        for item in items:
            try:
                full_path = os.path.join(self.current_path, item)
                if os.path.isdir(full_path):
                    ftype = "Folder"
                    size = "-"
                else:
                    ftype = "File"
                    size = self.human_readable_size(os.path.getsize(full_path))
                date = os.path.getmtime(full_path)
                rows.append((item, ftype, size, self.format_date(date)))
            except Exception:
                continue
        for item, ftype, size, date in rows:
            self.tree.insert("", "end", iid=item, values=(item, ftype, size, date), text=item)
    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            self.tree.focus(selected[0])
            self.tree.selection_set(selected)

    def format_date(self, timestamp):
        import datetime
        return datetime.datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

    def change_dir(self):
        new_path = self.path_var.get()
        if os.path.isdir(new_path):
            self.current_path = new_path
            self.load_files()
        else:
            messagebox.showerror("Error", "Invalid directory")

    def on_double_click(self, event):
        item = self.tree.focus()
        if not item:
            return
        full_path = os.path.join(self.current_path, item)
        if os.path.isdir(full_path):
            self.current_path = full_path
            self.path_var.set(self.current_path)
            self.load_files()

    def get_selected_items(self):
        items = self.tree.selection()
        if not items:
            messagebox.showinfo("Info", "No item selected.")
            return []
        return [os.path.join(self.current_path, item) for item in items]

    def copy_item(self):
        src_items = self.get_selected_items()
        if not src_items:
            return
        dst = filedialog.askdirectory(title="Select destination folder")
        if dst:
            errors = []
            for src in src_items:
                try:
                    if os.path.isdir(src):
                        shutil.copytree(src, os.path.join(dst, os.path.basename(src)))
                    else:
                        shutil.copy2(src, dst)
                except Exception as e:
                    errors.append(str(e))
            self.load_files()
            if errors:
                messagebox.showerror("Copy Errors", "\n".join(errors))

    def move_item(self):
        src_items = self.get_selected_items()
        if not src_items:
            return
        dst = filedialog.askdirectory(title="Select destination folder")
        if dst:
            errors = []
            for src in src_items:
                try:
                    shutil.move(src, os.path.join(dst, os.path.basename(src)))
                except Exception as e:
                    errors.append(str(e))
            self.load_files()
            if errors:
                messagebox.showerror("Move Errors", "\n".join(errors))

    def rename_item(self):
        src_items = self.get_selected_items()
        if not src_items:
            return
        errors = []
        for src in src_items:
            new_name = simpledialog.askstring("Rename", f"Enter new name for {os.path.basename(src)}:")
            if new_name:
                dst = os.path.join(self.current_path, new_name)
                try:
                    os.rename(src, dst)
                except Exception as e:
                    errors.append(str(e))
        self.load_files()
        if errors:
            messagebox.showerror("Rename Errors", "\n".join(errors))

    def delete_item(self):
        src_items = self.get_selected_items()
        if not src_items:
            return
        errors = []
        for src in src_items:
            if messagebox.askyesno("Delete", f"Are you sure you want to delete '{os.path.basename(src)}'?" ):
                try:
                    if os.path.isdir(src):
                        shutil.rmtree(src)
                    else:
                        os.remove(src)
                except Exception as e:
                    errors.append(str(e))
        self.load_files()
        if errors:
            messagebox.showerror("Delete Errors", "\n".join(errors))
    def sort_by_column(self, col, reverse):
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        if col == "size":
            l.sort(key=lambda t: int(t[0]) if t[0] != "-" else 0, reverse=reverse)
        else:
            l.sort(reverse=reverse)
        for index, (val, k) in enumerate(l):
            self.tree.move(k, "", index)
        self.tree.heading(col, command=lambda: self.sort_by_column(col, not reverse))
    def on_double_click(self, event):
        item = self.tree.focus()
        if not item:
            return
        full_path = os.path.join(self.current_path, item)
        if os.path.isdir(full_path):
            self.current_path = full_path
            self.path_var.set(self.current_path)
            self.load_files()
        else:
            # Show file details
            size_str = self.human_readable_size(os.path.getsize(full_path)) if os.path.isfile(full_path) else "-"
            details = f"Name: {os.path.basename(full_path)}\nType: {'Folder' if os.path.isdir(full_path) else 'File'}\nSize: {size_str}\nModified: {self.format_date(os.path.getmtime(full_path))}"
            messagebox.showinfo("File Details", details)

    def create_folder(self):
        folder_name = simpledialog.askstring("New Folder", "Enter folder name:")
        if folder_name:
            new_folder = os.path.join(self.current_path, folder_name)
            try:
                os.makedirs(new_folder)
                self.load_files()
            except Exception as e:
                messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = FileManagerApp()
    app.mainloop()

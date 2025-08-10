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
        
        # Back button
        back_btn = tk.Button(path_frame, text="↩ Back", command=self.go_back)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        # Path entry and buttons
        self.path_var = tk.StringVar(value=self.current_path)
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, width=80)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        go_btn = tk.Button(path_frame, text="Go", command=self.change_dir)
        go_btn.pack(side=tk.LEFT, padx=5)
        browse_btn = tk.Button(path_frame, text="Browse", command=self.browse_dir)
        browse_btn.pack(side=tk.LEFT, padx=5)

        # File list with scrollbar
        list_frame = tk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create Treeview
        self.tree = ttk.Treeview(list_frame)
        self.tree['columns'] = ('Type', 'Size', 'Modified')
        
        # Configure columns
        self.tree.column('#0', width=200, stretch=tk.YES)
        self.tree.column('Type', width=100, stretch=tk.NO)
        self.tree.column('Size', width=100, stretch=tk.NO)
        self.tree.column('Modified', width=150, stretch=tk.NO)
        
        # Configure headings
        self.tree.heading('#0', text='Name', anchor=tk.W)
        self.tree.heading('Type', text='Type', anchor=tk.W)
        self.tree.heading('Size', text='Size', anchor=tk.W)
        self.tree.heading('Modified', text='Modified', anchor=tk.W)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack everything
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.tree.bind('<Double-1>', self.on_double_click)

        # Filename entry
        filename_frame = tk.Frame(self)
        filename_frame.pack(fill=tk.X, padx=5, pady=2)
        tk.Label(filename_frame, text="Selected:").pack(side=tk.LEFT)
        self.filename_entry = tk.Entry(filename_frame)
        self.filename_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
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
        # Clear the tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            # List directory contents
            for item in os.listdir(self.current_path):
                # Skip hidden files and .git directory
                if item.startswith('.'):
                    continue
                    
                full_path = os.path.join(self.current_path, item)
                try:
                    # Get file info
                    stats = os.stat(full_path)
                    
                    # Determine type and size
                    if os.path.isdir(full_path):
                        file_type = "Folder"
                        size = "-"
                    else:
                        file_type = "File"
                        size = self.human_readable_size(stats.st_size)
                    
                    # Format date
                    modified = self.format_date(stats.st_mtime)
                    
                    # Insert into tree
                    self.tree.insert('', 'end', text=item, values=(file_type, size, modified))
                except (PermissionError, OSError):
                    # Skip files we can't access
                    continue
                except Exception as e:
                    # Log other errors but continue
                    print(f"Error processing {item}: {str(e)}")
                    continue
        except Exception as e:
            messagebox.showerror("Error", f"Error accessing directory: {str(e)}")
    def on_select(self, event=None):
        # Clear entry field
        self.filename_entry.delete(0, tk.END)
        
        # Get all selected items
        selected = self.tree.selection()
        
        # If exactly one item is selected, show its name in entry
        if len(selected) == 1:
            item = selected[0]
            name = self.tree.item(item, "text")
            self.filename_entry.insert(0, name)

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
            
    def go_back(self):
        # Get parent directory
        parent_path = os.path.dirname(self.current_path)
        
        # Check if we can go back (not at root)
        if parent_path and parent_path != self.current_path:
            self.current_path = parent_path
            self.path_var.set(self.current_path)
            self.load_files()
        else:
            messagebox.showinfo("Info", "Already at root directory")

    def on_double_click(self, event):
        # Get selected item
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return
            
        # Get item name and full path
        name = self.tree.item(item, "text")
        full_path = os.path.join(self.current_path, name)
        
        # If directory, navigate into it
        if os.path.isdir(full_path):
            self.current_path = full_path
            self.path_var.set(self.current_path)
            self.load_files()
        else:
            # For files, you could add custom handling here
            # For example, open with default application
            os.startfile(full_path)

    def get_selected_items(self):
        # Get selection
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Info", "No items selected")
            return []
            
        # Get full paths for selected items
        items = []
        for item in selection:
            name = self.tree.item(item, "text")
            items.append(os.path.join(self.current_path, name))
        return items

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
            def parse_size(s):
                if s == "-":
                    return 0
                num, unit = s.split()
                num = float(num)
                units = {'B': 1, 'KB': 1024, 'MB': 1024**2, 'GB': 1024**3, 'TB': 1024**4, 'PB': 1024**5}
                return num * units.get(unit, 1)
            l.sort(key=lambda t: parse_size(t[0]), reverse=reverse)
        else:
            l.sort(reverse=reverse)
        for index, (val, k) in enumerate(l):
            self.tree.move(k, "", index)
        self.tree.heading(col, command=lambda: self.sort_by_column(col, not reverse))
    def on_double_click(self, event):
        item = self.tree.focus()
        if not item:
            return
        name = self.tree.item(item, 'text')
        full_path = os.path.join(self.current_path, name)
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

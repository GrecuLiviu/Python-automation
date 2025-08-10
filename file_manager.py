import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
import mimetypes
import zipfile
from datetime import datetime
import subprocess
from PIL import Image, ImageTk
import io

class FileManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python File Manager")
        self.geometry("800x500")
        self.current_path = os.path.expanduser("~")
        
        # Initialize icons
        self.icons = {}
        self.load_icons()
        
        # Track selected items for operations
        self.selected_items = []
        
        # Create and configure widgets
        self.create_widgets()
        
    def load_icons(self):
        """Load and prepare icons for different file types"""
        # Define icon characters (you can replace these with actual icons or images)
        self.icons = {
            'folder': '📁',
            'file': '📄',
            'image': '🖼️',
            'text': '📝',
            'audio': '🎵',
            'video': '🎬',
            'archive': '📦',
            'pdf': '📕',
            'code': '💻',
            'unknown': '❓'
        }
        
    def get_file_icon(self, file_path):
        """Get the appropriate icon for a file based on its type"""
        if os.path.isdir(file_path):
            return self.icons['folder']
            
        # Get file type using mimetype
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type:
            main_type = mime_type.split('/')[0]
            if main_type in ['image', 'audio', 'video']:
                return self.icons[main_type]
                
        # Check file extension
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ['.txt', '.log', '.md']:
            return self.icons['text']
        elif ext in ['.pdf']:
            return self.icons['pdf']
        elif ext in ['.zip', '.rar', '.7z', '.tar', '.gz']:
            return self.icons['archive']
        elif ext in ['.py', '.java', '.cpp', '.html', '.css', '.js']:
            return self.icons['code']
            
        return self.icons['file']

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
        self.tree['columns'] = ('realname', 'Type', 'Size', 'Modified')
        # Hide the realname column
        self.tree['displaycolumns'] = ('Type', 'Size', 'Modified')
        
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
        
        # Create context menu
        self.create_context_menu()
        
        # Add keyboard shortcuts
        self.bind('<Control-c>', lambda e: self.copy_to_clipboard())
        self.bind('<Control-x>', lambda e: self.cut_items())
        self.bind('<Control-v>', lambda e: self.paste_items())
        self.bind('<Delete>', lambda e: self.delete_item())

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
    def open_item(self):
        """Open the selected item with default application"""
        items = self.get_selected_items()
        if not items:
            return
            
        for item in items:
            try:
                os.startfile(item)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open {os.path.basename(item)}: {str(e)}")
                
    def copy_to_clipboard(self):
        """Copy selected items to clipboard"""
        src_items = self.get_selected_items()
        if not src_items:
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(src_items))
        self.copied_items = src_items
        self.cut_operation = False
        messagebox.showinfo("Copied", f"Copied {len(src_items)} item(s) to clipboard.")
        
    def cut_items(self):
        """Mark selected items for cutting"""
        src_items = self.get_selected_items()
        if not src_items:
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(src_items))
        self.copied_items = src_items
        self.cut_operation = True
        messagebox.showinfo("Cut", f"Cut {len(src_items)} item(s) to clipboard.")

    def paste_items(self):
        """Paste items from clipboard"""
        if not hasattr(self, 'copied_items') or not self.copied_items:
            messagebox.showinfo("Paste", "Clipboard is empty.")
            return
            
        cut_operation = getattr(self, 'cut_operation', False)
        errors = []
        
        for src in self.copied_items:
            dst = os.path.join(self.current_path, os.path.basename(src))
            try:
                if cut_operation:
                    # Move operation
                    shutil.move(src, dst)
                else:
                    # Copy operation
                    if os.path.isdir(src):
                        shutil.copytree(src, dst)
                    else:
                        shutil.copy2(src, dst)
            except Exception as e:
                errors.append(f"Error processing {os.path.basename(src)}: {str(e)}")
                
        # Clear clipboard after cut operation
        if cut_operation:
            self.copied_items = []
            self.cut_operation = False
            
        self.load_files()
        
        if errors:
            messagebox.showerror("Paste Errors", "\n".join(errors))
            
    def rename_item(self):
        """Rename selected item"""
        items = self.get_selected_items()
        if not items or len(items) > 1:
            messagebox.showinfo("Rename", "Please select exactly one item to rename.")
            return
            
        src = items[0]
        old_name = os.path.basename(src)
        new_name = simpledialog.askstring("Rename", "Enter new name:", initialvalue=old_name)
        
        if new_name and new_name != old_name:
            try:
                dst = os.path.join(os.path.dirname(src), new_name)
                shutil.move(src, dst)
                self.load_files()
            except Exception as e:
                messagebox.showerror("Error", f"Could not rename file: {str(e)}")
                
    def delete_item(self):
        """Delete selected items"""
        items = self.get_selected_items()
        if not items:
            return
            
        if len(items) == 1:
            msg = f"Are you sure you want to delete '{os.path.basename(items[0])}'?"
        else:
            msg = f"Are you sure you want to delete {len(items)} items?"
            
        if messagebox.askyesno("Confirm Delete", msg):
            errors = []
            for item in items:
                try:
                    if os.path.isdir(item):
                        shutil.rmtree(item)
                    else:
                        os.remove(item)
                except Exception as e:
                    errors.append(f"Error deleting {os.path.basename(item)}: {str(e)}")
                    
            self.load_files()
            
            if errors:
                messagebox.showerror("Delete Errors", "\n".join(errors))
                
    def compress_items(self):
        """Compress selected items into a zip file"""
        items = self.get_selected_items()
        if not items:
            return
            
        # Ask for zip file name
        default_name = "archive.zip"
        if len(items) == 1:
            default_name = os.path.basename(items[0]) + ".zip"
            
        zip_path = filedialog.asksaveasfilename(
            defaultextension=".zip",
            initialfile=default_name,
            filetypes=[("Zip files", "*.zip"), ("All files", "*.*")]
        )
        
        if not zip_path:
            return
            
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for item in items:
                    if os.path.isdir(item):
                        base_path = os.path.dirname(item)
                        for root, _, files in os.walk(item):
                            for file in files:
                                file_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_path, base_path)
                                zf.write(file_path, arcname)
                    else:
                        zf.write(item, os.path.basename(item))
                        
            messagebox.showinfo("Success", "Items compressed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error creating zip file: {str(e)}")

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
            items = []
            for item in os.listdir(self.current_path):
                # Skip hidden files and .git directory
                if item.startswith('.'):
                    continue
                    
                full_path = os.path.join(self.current_path, item)
                try:
                    # Get file info
                    stats = os.stat(full_path)
                    
                    # Get icon and type
                    icon = self.get_file_icon(full_path)
                    if os.path.isdir(full_path):
                        file_type = "Folder"
                        size = "-"
                    else:
                        file_type = "File"
                        size = self.human_readable_size(stats.st_size)
                    
                    # Format date
                    modified = datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    
                    # Store item info
                    items.append((item, icon, file_type, size, modified, stats.st_mtime))
                    
                except (PermissionError, OSError):
                    continue
                except Exception as e:
                    print(f"Error processing {item}: {str(e)}")
                    continue
                    
            # Sort items (folders first, then by name)
            items.sort(key=lambda x: (x[2] != "Folder", x[0].lower()))
            
            # Insert items into tree
            for item, icon, file_type, size, modified, _ in items:
                # Store both display text (with icon) and actual name separately
                display_text = f"{icon} {item}"
                iid = self.tree.insert('', 'end', text=display_text, 
                                     values=(item, file_type, size, modified),
                                     tags=(file_type.lower(),))
                # Store the mapping between tree item and actual name
                self.tree.set(iid, 'realname', item)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error accessing directory: {str(e)}")
            
    def create_context_menu(self):
        """Create the right-click context menu"""
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="Open", command=self.open_item)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Copy", command=self.copy_to_clipboard)
        self.context_menu.add_command(label="Cut", command=self.cut_items)
        self.context_menu.add_command(label="Paste", command=self.paste_items)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Rename", command=self.rename_item)
        self.context_menu.add_command(label="Delete", command=self.delete_item)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Compress", command=self.compress_items)
        
        # Bind right-click event
        self.tree.bind("<Button-3>", self.show_context_menu)
        
    def show_context_menu(self, event):
        """Show the context menu at mouse position"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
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
        """Handle double-click on items using the actual filename without icons"""
        # Get selected item
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return
            
        try:
            # Get the actual filename from the realname column
            name = self.tree.set(item, 'realname')
            full_path = os.path.join(self.current_path, name)
            
            # If directory, navigate into it
            if os.path.isdir(full_path):
                self.current_path = full_path
                self.path_var.set(self.current_path)
                self.load_files()
            else:
                # For files, open with default application
                os.startfile(full_path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not access {name}: {str(e)}")

    def get_selected_items(self):
        """Get the full paths of selected items, using the actual filename without icons"""
        # Get selection
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Info", "No items selected")
            return []
            
        # Get full paths for selected items
        items = []
        for item in selection:
            # Get the actual filename from the realname column
            name = self.tree.set(item, 'realname')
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

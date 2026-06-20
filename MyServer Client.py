import tkinter as tk
from tkinter import messagebox, filedialog
import socket
import os

class FileClientGUI:
    def __init__(self, master):
        self.master = master
        master.title("MyServer Client")
        master.geometry("700x700")  # Larger window

        # Top frame for server IP, connect, and action buttons
        self.top_frame = tk.Frame(master)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        # Server IP input
        self.ip_label = tk.Label(self.top_frame, text="Server IP:")
        self.ip_label.pack(side=tk.LEFT, padx=5, pady=5)
        self.ip_entry = tk.Entry(self.top_frame)
        self.ip_entry.pack(side=tk.LEFT, padx=5, pady=5)
        self.ip_entry.insert(0, "127.0.0.1")

        # Connect button
        self.connect_button = tk.Button(self.top_frame, text="Connect", command=self.connect)
        self.connect_button.pack(side=tk.LEFT, padx=5, pady=5)

        # Action buttons aligned along the very top right
        self.btn_frame = tk.Frame(self.top_frame)
        self.btn_frame.pack(side=tk.RIGHT, padx=5)

        self.refresh_button = tk.Button(self.btn_frame, text="Refresh File List", command=self.list_files, state=tk.DISABLED)
        self.download_button = tk.Button(self.btn_frame, text="Download Selected", command=self.download_selected, state=tk.DISABLED)
        self.upload_button = tk.Button(self.btn_frame, text="Upload File", command=self.upload_file, state=tk.DISABLED)

        self.refresh_button.pack(side=tk.LEFT, padx=2)
        self.download_button.pack(side=tk.LEFT, padx=2)
        self.upload_button.pack(side=tk.LEFT, padx=2)

        # File list box that takes up all remaining space
        self.file_listbox = tk.Listbox(master, width=70)
        self.file_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        self.sock = None

    def connect(self):
        server_ip = self.ip_entry.get()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((server_ip, 5001))
            # Connection success - enable buttons
            self.refresh_button.config(state=tk.NORMAL)
            self.download_button.config(state=tk.NORMAL)
            self.upload_button.config(state=tk.NORMAL)
            self.list_files()
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))
            self.sock = None

    def list_files(self):
        if not self.sock:
            return
        try:
            self.sock.sendall(b"LIST")
            data = self.sock.recv(4096).decode('utf-8')
            files = data.splitlines()
            self.file_listbox.delete(0, tk.END)
            for f in files:
                self.file_listbox.insert(tk.END, f)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def download_selected(self):
        if not self.sock:
            return
        selected = self.file_listbox.curselection()
        if not selected:
            messagebox.showinfo("Select a file", "Please select a file to download.")
            return
        filename = self.file_listbox.get(selected[0])
        save_as = filedialog.asksaveasfilename(initialfile=filename)
        if not save_as:
            return
        try:
            command = f"GET {filename}"
            self.sock.sendall(command.encode('utf-8'))
            filesize_data = self.sock.recv(8)
            filesize = int.from_bytes(filesize_data, 'big')
            received = 0
            with open(save_as, 'wb') as f:
                while received < filesize:
                    chunk = self.sock.recv(4096)
                    if not chunk:
                        break
                    f.write(chunk)
                    received += len(chunk)
            messagebox.showinfo("Download", f"Downloaded {filename} successfully.")
        except Exception as e:
            messagebox.showerror("Download Error", str(e))

    def upload_file(self):
        filename = filedialog.askopenfilename()
        if not filename:
            return
        try:
            self.sock.sendall(b"UPLOAD")
            filename_bytes = os.path.basename(filename).encode('utf-8')
            self.sock.sendall(len(filename_bytes).to_bytes(4, 'big'))
            self.sock.sendall(filename_bytes)
            filesize = os.path.getsize(filename)
            self.sock.sendall(filesize.to_bytes(8, 'big'))
            with open(filename, 'rb') as f:
                while True:
                    data = f.read(4096)
                    if not data:
                        break
                    self.sock.sendall(data)
            response = self.sock.recv(1024)
            if response == b"UPLOAD SUCCESS":
                messagebox.showinfo("Upload", "File uploaded successfully.")
                self.list_files()
            else:
                messagebox.showerror("Upload", "Failed to upload file.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = FileClientGUI(root)
    root.mainloop()
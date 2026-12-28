import tkinter as tk
import threading
import os
from tkinter import filedialog, messagebox, ttk
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError
import sys



def get_ffmpeg_location() -> str | None:
    base = (
        getattr(sys, "_MEIPASS", None)
        or os.path.dirname(os.path.abspath(sys.argv[0]))
    )
    for candidate in (base, os.path.join(base, "bin"), os.path.join(base, "tools")):
        if os.path.isfile(os.path.join(candidate, "ffmpeg.exe")):
            return candidate
    return None


class YTDLP:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("YouTube to MP3 Downloader")
        self.root.geometry("400x200")
        self.root.resizable(False, False)
        
        self.download_dir = tk.StringVar(value = os.path.join(os.path.expanduser("~"), "Downloads"))
        self.url_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")
        
        self.fun_UI()
        
    def choose_folder(self) -> None:
        folder = filedialog.askdirectory(initialdir=self.download_dir.get())
        if folder:
            self.download_dir.set(folder)
            
    def start_download(self) -> None:
        url = self.url_var.get().strip()
        folder = self.download_dir.get().strip()
        if not url:
            messagebox.showerror("Error", "Enter valid YouTube URL")
            return
        if not os.path.isdir(folder):
            messagebox.showerror("Error", "choose valid download location")
            return
        
        self.download_button.config(state = "disabled")
        self.progress["value"] = 0
        self.status_var.set("Downloading...")
        
        threading.Thread(target=self.download_mp3, args=(url, folder), daemon=True).start()
        
    def fun_UI(self) -> None:
        pad = {"padx": 14, "pady": 6}
        
        tk.Label(self.root, text = "YouTube URL:").pack(anchor = "w", **pad)
        self.url_entry = tk.Entry(self.root, textvariable = self.url_var, width = 50)
        self.url_entry.pack(fill = "x", padx = 14)
        
        tk.Label(self.root, text = "Choose folder:").pack(anchor = "w", **pad)
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill = "x", padx = 14)
        
        tk.Entry(folder_frame, textvariable = self.download_dir, state = "readonly").pack(side = "left", fill = "x", expand = True, padx=(0,0))
        tk.Button(folder_frame, text = "Browse...", command = self.choose_folder).pack(side = "right", padx=(0,0))
        
        self.download_button = tk.Button(self.root, text = "Download MP3", command = self.start_download, bg = "#4CAF50", fg = "white", height = 2,)
        self.download_button.pack(fill = "x", padx = 14, pady = 10)
        
        self.progress = ttk.Progressbar(self.root, mode = "determinate", maximum = 100)
        self.progress.pack(fill="x", padx = 14)
        tk.Label(self.root, textvariable = self.status_var, fg="#455666").pack(anchor = "w", padx = 14, pady = 4)
        
        
    def set_status(self, text: str, progress: float | None = None) -> None:
        def update() -> None:
            self.status_var.set(text)
            if progress is not None:
                self.progress["value"] = progress
        self.root.after(0, update)
        
    def progression(self, d: dict) -> None:
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            percentage = (downloaded / total * 100) if total else 0.0
            self.set_status(f"Download... {percentage: .1f}%", percentage)
        elif d["status"] == "finished":
            self.set_status("Converting to MP3...", 100)
        
    def download_mp3(self, url: str, folder: str) -> None:
        ffmpeg_loc = get_ffmpeg_location()
        ydl_options = {
            "format": "ba/b",
            "noplaylist": True,
            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
            "progress_hooks": [self.progression],
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
            "quiet": True,
            "noprogress": True,
            
        }
        if ffmpeg_loc:
            ydl_options["ffmpeg_location"] = ffmpeg_loc
        
        try:
            with YoutubeDL(ydl_options) as ydl:
                ydl.download([url])
            self.set_status("Download completed!", 100)
            self.root.after(0, lambda: self.url_var.set(""))
            self.root.after(0, lambda: messagebox.showinfo("Success", "Download completed!"))
        except DownloadError as exc:
            self.set_status("Download failed!", 0)
            self.root.after(0, lambda: messagebox.showerror("Error", f"Download failed: {exc}"))
        except Exception as exc:
            self.set_status("Download error!", 0)
            self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred: {exc}"))    
        finally:
            self.root.after(0, lambda: self.download_button.config(state="normal"))
            
            

        
    
        
        
if __name__ == "__main__":
    root = tk.Tk()
    app = YTDLP(root)
    root.mainloop()        
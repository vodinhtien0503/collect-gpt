import pandas as pd
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import math
from pathlib import Path

def split_excel_gui():
    """Giao diện đơn giản để chia file Excel"""
    
    # Tạo window
    root = tk.Tk()
    root.title("Split Excel File")
    root.geometry("400x300")
    
    # Biến toàn cục
    selected_file = tk.StringVar()
    rows_per_file = tk.IntVar(value=1000)
    output_folder = tk.StringVar()
    
    def select_file():
        """Chọn file Excel"""
        file_path = filedialog.askopenfilename(
            title="Chọn file Excel cần chia",
            filetypes=[("Excel files", "*.xlsx *.xls *.xlsm")]
        )
        if file_path:
            selected_file.set(file_path)
            # Đọc file để hiển thị thông tin
            try:
                df = pd.read_excel(file_path)
                info_label.config(text=f"File: {Path(file_path).name}\nRows: {len(df):,}\nColumns: {len(df.columns)}")
            except:
                info_label.config(text="Không thể đọc file")
    
    def select_folder():
        """Chọn folder output"""
        folder_path = filedialog.askdirectory(title="Chọn folder lưu file output")
        if folder_path:
            output_folder.set(folder_path)
    
    def split_file():
        """Thực hiện chia file"""
        file_path = selected_file.get()
        if not file_path:
            messagebox.showerror("Lỗi", "Vui lòng chọn file Excel")
            return
        
        rows = rows_per_file.get()
        if rows <= 0:
            messagebox.showerror("Lỗi", "Số rows phải > 0")
            return
        
        folder = output_folder.get()
        if not folder:
            messagebox.showerror("Lỗi", "Vui lòng chọn folder output")
            return
        
        try:
            # Đọc file
            df = pd.read_excel(file_path)
            total_rows = len(df)
            
            if total_rows <= rows:
                messagebox.showinfo("Thông báo", f"File chỉ có {total_rows} rows, không cần chia")
                return
            
            # Tạo folder output
            output_path = Path(folder)
            output_path.mkdir(exist_ok=True)
            
            # Chia file
            num_files = math.ceil(total_rows / rows)
            success_count = 0
            
            for i in range(num_files):
                start_idx = i * rows
                end_idx = min((i + 1) * rows, total_rows)
                chunk_df = df.iloc[start_idx:end_idx].copy()
                
                chunk_filename = f"{Path(file_path).stem}_chunk_{i+1}_of_{num_files}.xlsx"
                output_file = output_path / chunk_filename
                
                chunk_df.to_excel(output_file, index=False)
                success_count += 1
            
            messagebox.showinfo("Thành công", 
                f"Đã chia thành công!\n\n"
                f"File gốc: {total_rows:,} rows\n"
                f"Đã tạo: {success_count} file\n"
                f"Mỗi file: {rows:,} rows\n"
                f"Folder: {folder}")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi chia file: {str(e)}")
    
    # Giao diện
    tk.Label(root, text="Split Excel File", font=("Arial", 16, "bold")).pack(pady=10)
    
    # Chọn file
    file_frame = tk.Frame(root)
    file_frame.pack(pady=10, padx=20, fill="x")
    tk.Label(file_frame, text="File Excel:").pack(anchor="w")
    tk.Entry(file_frame, textvariable=selected_file, width=50).pack(side="left", fill="x", expand=True)
    tk.Button(file_frame, text="Chọn...", command=select_file).pack(side="right", padx=(5,0))
    
    # Thông tin file
    global info_label
    info_label = tk.Label(root, text="", fg="blue")
    info_label.pack(pady=5)
    
    # Số rows mỗi file
    rows_frame = tk.Frame(root)
    rows_frame.pack(pady=10, padx=20, fill="x")
    tk.Label(rows_frame, text="Rows mỗi file:").pack(side="left")
    tk.Entry(rows_frame, textvariable=rows_per_file, width=10).pack(side="left", padx=(5,0))
    
    # Chọn folder output
    folder_frame = tk.Frame(root)
    folder_frame.pack(pady=10, padx=20, fill="x")
    tk.Label(folder_frame, text="Folder output:").pack(anchor="w")
    tk.Entry(folder_frame, textvariable=output_folder, width=50).pack(side="left", fill="x", expand=True)
    tk.Button(folder_frame, text="Chọn...", command=select_folder).pack(side="right", padx=(5,0))
    
    # Nút chia file
    tk.Button(root, text="CHIA FILE", command=split_file, 
              bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=20)
    
    root.mainloop()

if __name__ == "__main__":
    split_excel_gui()

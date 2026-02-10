import pandas as pd
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import sys
import math

def split_excel_file(input_file=None, rows_per_file=1000, output_folder=None):
    """
    Chia 1 file Excel lớn thành nhiều file nhỏ.
    
    Args:
        input_file: Đường dẫn file Excel cần chia
        rows_per_file: Số rows mỗi file nhỏ (default: 1000)
        output_folder: Folder lưu file output (nếu None sẽ tạo folder mới)
    """
    # Nếu không có input_file, mở dialog để chọn
    if not input_file:
        root = tk.Tk()
        root.withdraw()  # Ẩn window chính
        input_file = filedialog.askopenfilename(
            title="Chọn file Excel cần chia",
            filetypes=[("Excel files", "*.xlsx *.xls *.xlsm")]
        )
        root.destroy()
        
        if not input_file:
            print("❌ Không chọn file. Thoát.")
            return False
    
    input_file = Path(input_file)
    
    # Đọc file Excel
    try:
        print(f"📁 Đang đọc file: {input_file}")
        df = pd.read_excel(input_file)
        total_rows = len(df)
        
        print(f"📊 Thông tin file:")
        print(f"  - Tổng số rows: {total_rows:,}")
        print(f"  - Tổng số columns: {len(df.columns)}")
        print(f"  - Số rows mỗi file: {rows_per_file:,}")
        
        if total_rows <= rows_per_file:
            print(f"⚠️  File chỉ có {total_rows} rows, không cần chia.")
            return False
        
    except Exception as e:
        print(f"❌ Lỗi khi đọc file: {str(e)}")
        return False
    
    # Tạo folder output
    if not output_folder:
        output_folder = input_file.parent / f"{input_file.stem}_split"
    else:
        output_folder = Path(output_folder)
    
    output_folder.mkdir(exist_ok=True)
    
    # Tính số file cần tạo
    num_files = math.ceil(total_rows / rows_per_file)
    
    print(f"\n🔄 Đang chia thành {num_files} file...")
    
    # Chia và lưu các file
    success_count = 0
    
    for i in range(num_files):
        start_idx = i * rows_per_file
        end_idx = min((i + 1) * rows_per_file, total_rows)
        
        # Lấy chunk data
        chunk_df = df.iloc[start_idx:end_idx].copy()
        
        # Tạo tên file output
        chunk_filename = f"{input_file.stem}_chunk_{i+1}_of_{num_files}.xlsx"
        output_file = output_folder / chunk_filename
        
        try:
            # Lưu file
            chunk_df.to_excel(output_file, index=False)
            success_count += 1
            print(f"  ✓ {chunk_filename} - {len(chunk_df)} rows")
            
        except Exception as e:
            print(f"  ✗ {chunk_filename} - Lỗi: {str(e)}")
    
    # Báo cáo kết quả
    print(f"\n✅ Hoàn thành!")
    print(f"📁 Folder output: {output_folder}")
    print(f"📊 Đã tạo: {success_count}/{num_files} file")
    print(f"📊 Tổng rows đã xử lý: {total_rows:,}")
    
    return True

def split_excel_with_args():
    """
    Chia với tham số dòng lệnh.
    Usage: python split_excel.py <input_file> [rows_per_file] [output_folder]
    """
    if len(sys.argv) < 2:
        print("Usage: python split_excel.py <input_file> [rows_per_file] [output_folder]")
        print("Hoặc chạy không có tham số để chọn file bằng GUI")
        return
    
    input_file = sys.argv[1]
    rows_per_file = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    output_folder = sys.argv[3] if len(sys.argv) > 3 else None
    
    split_excel_file(input_file, rows_per_file, output_folder)

def split_excel_interactive():
    """
    Chia với giao diện tương tác.
    """
    root = tk.Tk()
    root.withdraw()
    
    # Chọn file input
    input_file = filedialog.askopenfilename(
        title="Chọn file Excel cần chia",
        filetypes=[("Excel files", "*.xlsx *.xls *.xlsm")]
    )
    
    if not input_file:
        root.destroy()
        return False
    
    # Nhập số rows mỗi file
    rows_per_file = simpledialog.askinteger(
        "Số rows mỗi file",
        "Nhập số rows cho mỗi file nhỏ:",
        initialvalue=1000,
        minvalue=1,
        maxvalue=100000
    )
    
    if not rows_per_file:
        root.destroy()
        return False
    
    # Chọn folder output
    output_folder = filedialog.askdirectory(
        title="Chọn folder lưu file output"
    )
    
    root.destroy()
    
    if not output_folder:
        print("❌ Không chọn folder output.")
        return False
    
    return split_excel_file(input_file, rows_per_file, output_folder)

if __name__ == "__main__":
    print("🔧 SPLIT EXCEL FILE")
    print("="*50)
    
    # Kiểm tra có tham số dòng lệnh không
    if len(sys.argv) > 1:
        split_excel_with_args()
    else:
        # Chạy với giao diện tương tác
        split_excel_interactive()

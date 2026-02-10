import pandas as pd
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import sys

def merge_excel_files(folder_path=None, output_file=None):
    """
    Merge tất cả file Excel trong folder thành 1 file.
    
    Args:
        folder_path: Đường dẫn đến folder chứa file Excel
        output_file: Đường dẫn file output (nếu None sẽ tự động tạo)
    """
    # Nếu không có folder_path, mở dialog để chọn
    if not folder_path:
        root = tk.Tk()
        root.withdraw()  # Ẩn window chính
        folder_path = filedialog.askdirectory(title="Chọn folder chứa file Excel")
        root.destroy()
        
        if not folder_path:
            print("❌ Không chọn folder. Thoát.")
            return False
    
    folder_path = Path(folder_path)
    
    # Tìm tất cả file Excel
    excel_files = []
    for ext in ['*.xlsx', '*.xls', '*.xlsm']:
        excel_files.extend(folder_path.glob(ext))
    
    if not excel_files:
        print(f"❌ Không tìm thấy file Excel trong folder: {folder_path}")
        return False
    
    print(f"📁 Đang xử lý folder: {folder_path}")
    print(f"📊 Tìm thấy {len(excel_files)} file Excel:")
    
    # Đọc và merge tất cả file
    all_data = []
    file_count = 0
    
    for excel_file in sorted(excel_files):
        try:
            # Đọc file Excel
            df = pd.read_excel(excel_file)            
            all_data.append(df)
            file_count += 1
            print(f"  ✓ {excel_file.name} - {len(df)} rows")
            
        except Exception as e:
            print(f"  ✗ {excel_file.name} - Lỗi: {str(e)}")
    
    if not all_data:
        print("❌ Không có dữ liệu để merge")
        return False
    
    # Merge tất cả dataframes
    merged_df = pd.concat(all_data, ignore_index=True)
    
    # Tạo tên file output
    if not output_file:
        output_file = folder_path / f"merged_excel_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    else:
        output_file = Path(output_file)
    
    # Lưu file output
    try:
        merged_df.to_excel(output_file, index=False)
        print(f"\n✅ Đã tạo file merged thành công!")
        print(f"📁 File output: {output_file}")
        print(f"📊 Tổng số rows: {len(merged_df)}")
        print(f"📊 Tổng số columns: {len(merged_df.columns)}")
        print(f"📊 Số file đã merge: {file_count}")
        
        # Hiển thị thông tin columns
        print(f"\n📋 Các columns:")
        for i, col in enumerate(merged_df.columns, 1):
            print(f"  {i}. {col}")
        
        return True
        
    except Exception as e:
        print(f"❌ Lỗi khi lưu file: {str(e)}")
        return False

def merge_excel_with_args():
    """
    Merge với tham số dòng lệnh.
    Usage: python merge_excel.py <folder_path> [output_file]
    """
    if len(sys.argv) < 2:
        print("Usage: python merge_excel.py <folder_path> [output_file]")
        print("Hoặc chạy không có tham số để chọn folder bằng GUI")
        return
    
    folder_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    merge_excel_files(folder_path, output_file)

if __name__ == "__main__":
    print("🔧 MERGE EXCEL FILES")
    print("="*50)
    
    # Kiểm tra có tham số dòng lệnh không
    if len(sys.argv) > 1:
        merge_excel_with_args()
    else:
        # Chạy với GUI
        merge_excel_files()

import json
import os
from pathlib import Path

def clean_json_file(file_path):
    """
    Đọc file JSON và loại bỏ các phần tử không phải là object.
    Trả về số lượng phần tử đã loại bỏ.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print(f"⚠️  {file_path}: Không phải là array, bỏ qua")
            return 0
        
        original_count = len(data)
        cleaned_data = []
        
        for item in data:
            # Nếu item là string, thử parse nó thành object
            if isinstance(item, str):
                try:
                    parsed_item = json.loads(item)
                    if isinstance(parsed_item, dict):
                        cleaned_data.append(item)
                except json.JSONDecodeError:
                    pass
            # Nếu item đã là dict (object), giữ lại
            elif isinstance(item, dict):
                cleaned_data.append(item)
        
        removed_count = original_count - len(cleaned_data)
        
        if removed_count > 0:
            # Ghi đè file với dữ liệu đã làm sạch
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(cleaned_data, f, ensure_ascii=False, indent=4)
            print(f"✓ {file_path}: Đã loại bỏ {removed_count}/{original_count} phần tử")
        else:
            print(f"○ {file_path}: Không có phần tử nào cần loại bỏ")
        
        return removed_count
    
    except Exception as e:
        print(f"✗ Lỗi khi xử lý {file_path}: {str(e)}")
        return 0

def process_folder(folder_path):
    """
    Xử lý tất cả các file JSON trong folder và các subfolder.
    """
    folder = Path(folder_path)
    
    if not folder.exists():
        print(f"✗ Folder không tồn tại: {folder_path}")
        return
    
    json_files = list(folder.rglob("*.json"))
    
    if not json_files:
        print(f"⚠️  Không tìm thấy file JSON nào trong {folder_path}")
        return
    
    print(f"\n{'='*70}")
    print(f"Tìm thấy {len(json_files)} file JSON")
    print(f"{'='*70}\n")
    
    total_removed = 0
    processed_files = 0
    
    for json_file in json_files:
        removed = clean_json_file(json_file)
        total_removed += removed
        if removed >= 0:
            processed_files += 1
    
    print(f"\n{'='*70}")
    print(f"Hoàn thành!")
    print(f"Đã xử lý: {processed_files}/{len(json_files)} files")
    print(f"Tổng số phần tử đã loại bỏ: {total_removed}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    # Đường dẫn đến folder chứa dữ liệu
    folder_path = r"d:\collect-data-gpt\data-gpt-29-01"
    
    print("Bắt đầu xử lý các file JSON...")
    process_folder(folder_path)

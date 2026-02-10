import json
import os
from pathlib import Path

def merge_json_files_in_subfolder(subfolder_path):
    """
    Merge tất cả các file JSON trong một subfolder thành một file duy nhất.
    """
    subfolder = Path(subfolder_path)
    json_files = sorted(subfolder.glob("*.json"))
    
    if not json_files:
        return None, 0
    
    merged_data = []
    total_items = 0
    
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                # Parse các string JSON thành objects
                for item in data:
                    if isinstance(item, str):
                        try:
                            parsed_item = json.loads(item)
                            merged_data.append(parsed_item)
                            total_items += 1
                        except json.JSONDecodeError:
                            pass
                    elif isinstance(item, dict):
                        merged_data.append(item)
                        total_items += 1
            
            print(f"  ✓ Đã đọc {json_file.name}: {len(data)} phần tử")
        
        except Exception as e:
            print(f"  ✗ Lỗi khi đọc {json_file.name}: {str(e)}")
    
    return merged_data, total_items

def process_all_subfolders(root_folder):
    """
    Xử lý tất cả các subfolder trong folder gốc.
    """
    root = Path(root_folder)
    
    if not root.exists():
        print(f"✗ Folder không tồn tại: {root_folder}")
        return
    
    # Tìm tất cả các subfolder
    subfolders = [f for f in root.iterdir() if f.is_dir()]
    
    if not subfolders:
        print(f"⚠️  Không tìm thấy subfolder nào trong {root_folder}")
        return
    
    print(f"\n{'='*70}")
    print(f"Tìm thấy {len(subfolders)} subfolder")
    print(f"{'='*70}\n")
    
    total_merged_files = 0
    total_items_merged = 0
    
    for subfolder in sorted(subfolders):
        print(f"\n📁 Đang xử lý: {subfolder.name}")
        print(f"{'-'*70}")
        
        merged_data, item_count = merge_json_files_in_subfolder(subfolder)
        
        if merged_data:
            # Tạo tên file output
            output_file = subfolder / f"{subfolder.name}_merged.json"
            
            # Ghi file với format đẹp
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(merged_data, f, ensure_ascii=False, indent=2)
            
            print(f"\n  ✅ Đã tạo file: {output_file.name}")
            print(f"  📊 Tổng số phần tử: {item_count}")
            
            total_merged_files += 1
            total_items_merged += item_count
        else:
            print(f"  ⚠️  Không có dữ liệu để merge")
    
    print(f"\n{'='*70}")
    print(f"Hoàn thành!")
    print(f"Đã tạo: {total_merged_files} file merged")
    print(f"Tổng số phần tử: {total_items_merged}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    # Đường dẫn đến folder chứa dữ liệu
    folder_path = r"d:\collect-data-gpt\data-gpt-29-01"
    
    print("Bắt đầu merge các file JSON...")
    process_all_subfolders(folder_path)

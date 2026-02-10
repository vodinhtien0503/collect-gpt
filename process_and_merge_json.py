import json
import os
import re
from pathlib import Path
import shutil

def fix_json_string(json_str):
    """
    Sửa các lỗi cú pháp JSON phổ biến trong string.
    """
    if not isinstance(json_str, str):
        return None
    
    try:
        # Thử parse trước
        parsed = json.loads(json_str)
        if isinstance(parsed, dict):
            return parsed
    except:
        pass
    
    # Sửa lỗi: loại bỏ khoảng trắng thừa trước dấu ngoặc kép đóng
    # Pattern: "text +2 " → "text +2"
    fixed = re.sub(r'([^\s:])\s+(")', r'\1\2', json_str)
    
    # Sửa lỗi: thiếu dấu ngoặc nhọn đóng
    open_braces = fixed.count('{')
    close_braces = fixed.count('}')
    if open_braces > close_braces:
        missing = open_braces - close_braces
        # Thêm } thiếu trước "]
        if '"]' in fixed[-100:]:
            pos = fixed.rfind('"]')
            fixed = fixed[:pos] + ('}' * missing) + fixed[pos:]
        elif '],"' in fixed[-100:]:
            pos = fixed.rfind('],"')
            fixed = fixed[:pos] + ('}' * missing) + fixed[pos:]
    
    try:
        parsed = json.loads(fixed)
        if isinstance(parsed, dict):
            return parsed
    except:
        pass
    
    return None

def clean_and_parse_json_data(data):
    """
    Làm sạch dữ liệu JSON: loại bỏ các phần tử không phải object và parse string JSON.
    """
    cleaned_data = []
    
    if not isinstance(data, list):
        return cleaned_data
    
    for item in data:
        # Nếu item là string, thử parse nó thành object
        if isinstance(item, str):
            try:
                parsed_item = json.loads(item)
                if isinstance(parsed_item, dict):
                    cleaned_data.append(parsed_item)
            except json.JSONDecodeError:
                pass
        # Nếu item đã là dict (object), giữ lại
        elif isinstance(item, dict):
            cleaned_data.append(item)
    
    return cleaned_data

def process_subfolder(subfolder_path, output_folder, removed_folder):
    """
    Xử lý một subfolder: đọc tất cả file JSON, làm sạch và merge thành 1 file.
    """
    subfolder = Path(subfolder_path)
    json_files = sorted(subfolder.glob("*.json"))
    
    if not json_files:
        return None, 0, 0
    
    merged_data = []
    removed_data = []
    total_original = 0
    total_cleaned = 0
    
    print(f"\n📁 Đang xử lý: {subfolder.name}")
    print(f"{'-'*70}")
    
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            original_count = len(data) if isinstance(data, list) else 0
            file_cleaned_count = 0
            file_removed_count = 0
            
            # Xử lý và phân loại từng phần tử
            if isinstance(data, list):
                for item in data:
                    # Nếu item là dict (object), giữ lại
                    if isinstance(item, dict):
                        merged_data.append(item)
                        file_cleaned_count += 1
                    # Nếu item là string, thử parse thành object
                    elif isinstance(item, str):
                        # Bỏ qua error messages (không bắt đầu bằng {)
                        if not item.strip().startswith('{'):
                            removed_data.append(item)
                            file_removed_count += 1
                            continue
                        
                        # Thử parse JSON string
                        try:
                            parsed_item = json.loads(item)
                            if isinstance(parsed_item, dict):
                                merged_data.append(parsed_item)
                                file_cleaned_count += 1
                            else:
                                removed_data.append(item)
                                file_removed_count += 1
                        except json.JSONDecodeError:
                            # JSON string có lỗi cú pháp - thử sửa
                            fixed_item = fix_json_string(item)
                            if fixed_item:
                                merged_data.append(fixed_item)
                                file_cleaned_count += 1
                            else:
                                # Không sửa được -> loại bỏ
                                removed_data.append(item)
                                file_removed_count += 1
                    else:
                        # Các kiểu dữ liệu khác (number, boolean, null) -> loại bỏ
                        removed_data.append(item)
                        file_removed_count += 1
            
            total_original += original_count
            total_cleaned += file_cleaned_count
            
            if file_removed_count > 0:
                print(f"  ✓ {json_file.name}: {file_cleaned_count}/{original_count} phần tử (loại bỏ {file_removed_count})")
            else:
                print(f"  ✓ {json_file.name}: {file_cleaned_count} phần tử")
        
        except Exception as e:
            print(f"  ✗ Lỗi khi đọc {json_file.name}: {str(e)}")
    
    if merged_data:
        # Tạo output folder nếu chưa có
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Tạo tên file output
        output_file = output_path / f"{subfolder.name}_merged.json"
        
        # Ghi file với format đẹp
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(merged_data, f, ensure_ascii=False, indent=2)
        
        # Lưu các phần tử bị loại bỏ
        if removed_data:
            removed_path = Path(removed_folder)
            removed_path.mkdir(parents=True, exist_ok=True)
            removed_file = removed_path / f"{subfolder.name}_removed.json"
            with open(removed_file, 'w', encoding='utf-8') as f:
                json.dump(removed_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n  ✅ Đã tạo file: {output_file.name}")
        print(f"  📊 Tổng số phần tử: {total_cleaned}")
        if total_original > total_cleaned:
            print(f"  🗑️  Đã loại bỏ: {total_original - total_cleaned} phần tử không hợp lệ")
        
        return output_file, total_cleaned, total_original - total_cleaned
    
    return None, 0, 0

def process_all_subfolders(root_folder, output_folder, removed_folder):
    """
    Xử lý tất cả các subfolder: làm sạch và merge các file JSON.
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
    print(f"BẮT ĐẦU XỬ LÝ")
    print(f"{'='*70}")
    print(f"📂 Folder nguồn: {root_folder}")
    print(f"📂 Folder đích: {output_folder}")
    print(f"📂 Folder removed: {removed_folder}")
    print(f"📊 Số subfolder: {len(subfolders)}")
    print(f"{'='*70}")
    
    results = []
    total_files_created = 0
    total_items = 0
    total_removed = 0
    
    for subfolder in sorted(subfolders):
        output_file, item_count, removed_count = process_subfolder(subfolder, output_folder, removed_folder)
        
        if output_file:
            results.append({
                'subfolder': subfolder.name,
                'output_file': output_file.name,
                'items': item_count,
                'removed': removed_count
            })
            total_files_created += 1
            total_items += item_count
            total_removed += removed_count
    
    # Hiển thị báo cáo tổng kết
    print(f"\n{'='*70}")
    print(f"KẾT QUẢ TỔNG KẾT")
    print(f"{'='*70}")
    
    if results:
        print(f"\n📋 Chi tiết các file đã tạo:\n")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['output_file']}")
            print(f"   └─ Số phần tử: {result['items']:,}")
            if result['removed'] > 0:
                print(f"   └─ Đã loại bỏ: {result['removed']:,} phần tử không hợp lệ")
        
        print(f"\n{'='*70}")
        print(f"✅ Đã tạo: {total_files_created} file merged")
        print(f"📊 Tổng số phần tử: {total_items:,}")
        if total_removed > 0:
            print(f"🗑️  Tổng số phần tử đã loại bỏ: {total_removed:,}")
        print(f"📁 Vị trí: {output_folder}")
        print(f"{'='*70}\n")
    else:
        print(f"⚠️  Không có file nào được tạo")

if __name__ == "__main__":
    # Cấu hình đường dẫn
    source_folder = r"d:\collect-data-gpt\data-gpt-04-02"
    output_folder = r"d:\collect-data-gpt\data-gpt-04-02\merged_output-data-gpt-04-02"
    removed_folder = r"d:\collect-data-gpt\data-gpt-04-02\removed_items_merge"
    
    print("\n🚀 CHƯƠNG TRÌNH XỬ LÝ VÀ MERGE FILE JSON")
    print("="*70)
    
    process_all_subfolders(source_folder, output_folder, removed_folder)
    
    print("✨ Hoàn thành!")

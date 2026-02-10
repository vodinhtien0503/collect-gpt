import json
import re
from pathlib import Path

def fix_json_string(json_str):
    """
    Sửa các lỗi cú pháp JSON phổ biến trong string.
    """
    if not isinstance(json_str, str):
        return json_str
    
    # Thử parse trước - nếu hợp lệ thì return luôn
    try:
        parsed = json.loads(json_str)
        if isinstance(parsed, dict):
            return parsed
    except:
        pass
    
    # Sửa các lỗi phổ biến
    fixed = json_str
    
    # 1. Loại bỏ khoảng trắng thừa SAU text content và TRƯỚC dấu ngoặc kép đóng
    # Pattern: "text +2 " → "text +2"
    # Chỉ áp dụng khi có ký tự không phải khoảng trắng trước khoảng trắng
    fixed = re.sub(r'([^\s:])\s+(")', r'\1\2', fixed)
    
    # 2. Sửa thiếu dấu ngoặc nhọn đóng ở cuối mỗi object trong array
    # Tìm pattern: ..."},{...} thiếu }
    # Đếm số { và } trong toàn bộ string
    open_braces = fixed.count('{')
    close_braces = fixed.count('}')
    
    if open_braces > close_braces:
        missing = open_braces - close_braces
        # Thêm } thiếu trước dấu ngoặc vuông cuối
        if '"]' in fixed[-50:]:  # Kiểm tra có kết thúc bằng array không
            # Tìm vị trí của "]
            pos = fixed.rfind('"]')
            if pos > 0:
                fixed = fixed[:pos] + ('}' * missing) + fixed[pos:]
        else:
            fixed = fixed + ('}' * missing)
    
    # 3. Sửa thiếu dấu ngoặc vuông đóng
    open_brackets = fixed.count('[')
    close_brackets = fixed.count(']')
    if open_brackets > close_brackets:
        missing = open_brackets - close_brackets
        fixed = fixed + (']' * missing)
    
    # Thử parse lại
    try:
        parsed = json.loads(fixed)
        if isinstance(parsed, dict):
            return parsed
    except Exception as e:
        # Thử cách khác: tìm và sửa lỗi cụ thể
        error_msg = str(e)
        if "Expecting ',' delimiter" in error_msg:
            # Lỗi thiếu dấu phẩy hoặc dấu ngoặc kép
            # Thử thêm dấu ngoặc kép đóng ở vị trí lỗi
            match = re.search(r'column (\d+)', error_msg)
            if match:
                pos = int(match.group(1)) - 1
                if pos < len(fixed):
                    # Thêm dấu ngoặc kép trước vị trí lỗi
                    fixed = fixed[:pos] + '"' + fixed[pos:]
                    try:
                        parsed = json.loads(fixed)
                        if isinstance(parsed, dict):
                            return parsed
                    except:
                        pass
        
        return None
    
    return None

def process_removed_file(input_file, output_file):
    """
    Xử lý file removed, sửa các JSON strings và lưu thành file hợp lệ.
    """
    print(f"\n📁 Đang xử lý: {Path(input_file).name}")
    print(f"{'-'*70}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    fixed_items = []
    failed_items = []
    
    for i, item in enumerate(data):
        if isinstance(item, str):
            # Bỏ qua error messages
            if not item.startswith('{'):
                print(f"  ⊘ Item {i+1}: Error message - bỏ qua")
                failed_items.append(item)
                continue
            
            # Thử sửa JSON string
            fixed = fix_json_string(item)
            if fixed:
                fixed_items.append(fixed)
                print(f"  ✓ Item {i+1}: Đã sửa thành công")
            else:
                failed_items.append(item)
                print(f"  ✗ Item {i+1}: Không thể sửa")
        elif isinstance(item, dict):
            # Đã là object hợp lệ
            fixed_items.append(item)
            print(f"  ✓ Item {i+1}: Đã hợp lệ")
    
    # Lưu kết quả
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if fixed_items:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(fixed_items, f, ensure_ascii=False, indent=2)
        
        print(f"\n  ✅ Đã lưu: {output_path.name}")
        print(f"  📊 Số items đã sửa: {len(fixed_items)}")
    
    if failed_items:
        failed_file = output_path.parent / f"{output_path.stem}_still_invalid.json"
        with open(failed_file, 'w', encoding='utf-8') as f:
            json.dump(failed_items, f, ensure_ascii=False, indent=2)
        print(f"  ⚠️  Số items không sửa được: {len(failed_items)}")
        print(f"  📁 Đã lưu vào: {failed_file.name}")
    
    return len(fixed_items), len(failed_items)

def process_all_removed_files(removed_folder, output_folder):
    """
    Xử lý tất cả các file removed trong folder.
    """
    removed_path = Path(removed_folder)
    output_path = Path(output_folder)
    
    if not removed_path.exists():
        print(f"✗ Folder không tồn tại: {removed_folder}")
        return
    
    removed_files = list(removed_path.glob("*_removed.json"))
    
    if not removed_files:
        print(f"⚠️  Không tìm thấy file *_removed.json trong {removed_folder}")
        return
    
    print(f"\n{'='*70}")
    print(f"BẮT ĐẦU SỬA CÁC FILE REMOVED")
    print(f"{'='*70}")
    print(f"📂 Folder nguồn: {removed_folder}")
    print(f"📂 Folder đích: {output_folder}")
    print(f"📊 Số file: {len(removed_files)}")
    print(f"{'='*70}")
    
    total_fixed = 0
    total_failed = 0
    
    for removed_file in sorted(removed_files):
        output_file = output_path / f"{removed_file.stem}_fixed.json"
        fixed, failed = process_removed_file(removed_file, output_file)
        total_fixed += fixed
        total_failed += failed
    
    # Báo cáo tổng kết
    print(f"\n{'='*70}")
    print(f"KẾT QUẢ TỔNG KẾT")
    print(f"{'='*70}")
    print(f"✅ Tổng số items đã sửa: {total_fixed}")
    print(f"⚠️  Tổng số items không sửa được: {total_failed}")
    print(f"📁 Vị trí: {output_folder}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    removed_folder = r"d:\collect-data-gpt\data-gpt-30-01\removed_items_merge"
    output_folder = r"d:\collect-data-gpt\data-gpt-30-01\fixed_items"
    
    print("\n🔧 CHƯƠNG TRÌNH SỬA JSON KHÔNG HỢP LỆ")
    print("="*70)
    
    process_all_removed_files(removed_folder, output_folder)
    
    print("✨ Hoàn thành!")

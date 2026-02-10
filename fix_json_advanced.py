import json
import re
from pathlib import Path

def fix_json_advanced(json_str):
    """
    Sửa JSON string với nhiều lỗi phức tạp.
    """
    if not isinstance(json_str, str) or not json_str.startswith('{'):
        return None
    
    # Thử parse trước
    try:
        parsed = json.loads(json_str)
        if isinstance(parsed, dict):
            return parsed
    except:
        pass
    
    fixed = json_str
    
    # 1. Loại bỏ khoảng trắng thừa trước dấu ngoặc kép đóng (sau text content)
    # Pattern: "text +2 " → "text +2"
    fixed = re.sub(r'([^\s:])\s+(")', r'\1\2', fixed)
    
    # 2. Sửa thiếu dấu ngoặc nhọn đóng trong array
    # Đếm { và }
    open_braces = fixed.count('{')
    close_braces = fixed.count('}')
    if open_braces > close_braces:
        missing = open_braces - close_braces
        # Tìm vị trí cuối array để thêm }
        if '"]' in fixed[-100:]:
            pos = fixed.rfind('"]')
            fixed = fixed[:pos] + ('}' * missing) + fixed[pos:]
        elif '],"' in fixed[-100:]:
            pos = fixed.rfind('],"')
            fixed = fixed[:pos] + ('}' * missing) + fixed[pos:]
    
    # Thử parse lại
    try:
        parsed = json.loads(fixed)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError as e:
        # Nếu vẫn lỗi, thử sửa lỗi cụ thể tại vị trí
        error_msg = str(e)
        if "Expecting ',' delimiter" in error_msg:
            match = re.search(r'column (\d+)', error_msg)
            if match:
                pos = int(match.group(1)) - 1
                # Kiểm tra context xung quanh vị trí lỗi
                if pos < len(fixed):
                    context_before = fixed[max(0, pos-20):pos]
                    context_after = fixed[pos:min(len(fixed), pos+20)]
                    
                    # Nếu thiếu dấu ngoặc kép đóng
                    if context_before.endswith(' ') and not context_after.startswith('"'):
                        fixed = fixed[:pos] + '"' + fixed[pos:]
                        try:
                            parsed = json.loads(fixed)
                            if isinstance(parsed, dict):
                                return parsed
                        except:
                            pass
        
        return None
    
    return None

def process_file(input_file, output_file):
    """Xử lý một file removed."""
    print(f"\n📁 {Path(input_file).name}")
    print(f"{'-'*70}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    fixed_items = []
    failed_items = []
    
    for i, item in enumerate(data, 1):
        if isinstance(item, str):
            if not item.startswith('{'):
                continue
            
            fixed = fix_json_advanced(item)
            if fixed:
                fixed_items.append(fixed)
                print(f"  ✓ Item {i}: Đã sửa")
            else:
                failed_items.append(item)
                print(f"  ✗ Item {i}: Không sửa được")
        elif isinstance(item, dict):
            fixed_items.append(item)
            print(f"  ✓ Item {i}: Đã hợp lệ")
    
    # Lưu kết quả
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if fixed_items:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(fixed_items, f, ensure_ascii=False, indent=2)
        print(f"\n  ✅ Đã lưu {len(fixed_items)} items vào: {output_path.name}")
    
    if failed_items:
        failed_file = output_path.parent / f"{output_path.stem}_failed.json"
        with open(failed_file, 'w', encoding='utf-8') as f:
            json.dump(failed_items, f, ensure_ascii=False, indent=2)
        print(f"  ⚠️  {len(failed_items)} items không sửa được: {failed_file.name}")
    
    return len(fixed_items), len(failed_items)

if __name__ == "__main__":
    removed_folder = Path(r"d:\collect-data-gpt\data-gpt-30-01\removed_items_merge")
    output_folder = Path(r"d:\collect-data-gpt\data-gpt-30-01\fixed_items_v2")
    
    print("\n🔧 SỬA JSON VỚI THUẬT TOÁN NÂNG CAO")
    print("="*70)
    
    removed_files = list(removed_folder.glob("*_removed.json"))
    total_fixed = 0
    total_failed = 0
    
    for removed_file in sorted(removed_files):
        output_file = output_folder / f"{removed_file.stem}_fixed.json"
        fixed, failed = process_file(removed_file, output_file)
        total_fixed += fixed
        total_failed += failed
    
    print(f"\n{'='*70}")
    print(f"KẾT QUẢ: ✅ {total_fixed} items đã sửa | ⚠️ {total_failed} items thất bại")
    print(f"{'='*70}\n")

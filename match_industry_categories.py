import json
import os
from pathlib import Path
from difflib import SequenceMatcher

def load_industry_categories(categories_file):
    """
    Đọc file industry-categories.json và tạo mapping.
    """
    with open(categories_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Tạo dictionary mapping từ value -> category info
    industry_mapping = {}
    
    for category in data['categories']:
        category_name = category['name']
        category_id = category['id']
        
        for filter_item in category['filters']:
            value = filter_item['value']
            industry_mapping[value] = {
                'category_id': category_id,
                'category_name': category_name,
                'keyword': value
            }
    
    return industry_mapping

def calculate_similarity(str1, str2):
    """
    Tính độ tương đồng giữa 2 chuỗi.
    """
    return SequenceMatcher(None, str1, str2).ratio()

def find_best_match(industry_text, industry_mapping, threshold=0.5):
    """
    Tìm category khớp nhất với industry_text.
    Ưu tiên: exact match > partial match > fuzzy matching.
    """
    if not industry_text or industry_text in ['不明', '', '不分明']:
        return None
    
    # 1. Exact match - khớp chính xác 100%
    if industry_text in industry_mapping:
        return industry_mapping[industry_text]
    
    # 2. Partial match - industry_text chứa trong keyword hoặc ngược lại
    # Ví dụ: "電力会社" khớp với "電力会社・新電力"
    best_match = None
    best_length = 0
    
    for keyword, category_info in industry_mapping.items():
        # Kiểm tra nếu industry_text là substring của keyword
        if industry_text in keyword:
            # Ưu tiên keyword ngắn hơn (khớp chính xác hơn)
            if best_match is None or len(keyword) < best_length:
                best_match = category_info
                best_length = len(keyword)
        # Hoặc keyword là substring của industry_text
        elif keyword in industry_text:
            if best_match is None or len(keyword) > best_length:
                best_match = category_info
                best_length = len(keyword)
    
    if best_match:
        return best_match
    
    # 3. Fuzzy matching - tìm keyword có độ tương đồng cao nhất
    best_score = threshold
    
    for keyword, category_info in industry_mapping.items():
        score = calculate_similarity(industry_text, keyword)
        if score > best_score:
            best_score = score
            best_match = category_info
    
    return best_match

def process_json_file(input_file, output_file, removed_file, industry_mapping):
    """
    Xử lý một file JSON: thêm 業種キーワード và loại bỏ phần tử không hợp lệ.
    """
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not isinstance(data, list):
        return 0, 0, 0
    
    processed_data = []
    removed_data = []
    matched_count = 0
    removed_count = 0
    
    for item in data:
        if not isinstance(item, dict):
            removed_data.append(item)
            removed_count += 1
            continue
        
        # Lấy giá trị 業界分類
        industry_classification = item.get('業界分類', '')
        
        # Nếu industry không rõ hoặc rỗng, giữ lại nhưng không mapping
        if industry_classification not in ['不明', '', '不分明']:
            # Tìm category khớp
            match = find_best_match(industry_classification, industry_mapping)
            
            if match:
                # Thêm field 業種キーワード - chỉ lưu keyword string
                item['業種キーワード'] = match['keyword']
                matched_count += 1
        
        # Giữ lại tất cả các phần tử (kể cả không có mapping)
        processed_data.append(item)
    
    # Ghi file output
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    
    # Ghi file removed items
    if removed_data:
        with open(removed_file, 'w', encoding='utf-8') as f:
            json.dump(removed_data, f, ensure_ascii=False, indent=2)
    
    return len(processed_data), matched_count, removed_count

def process_all_files(input_folder, output_folder, removed_folder, categories_file):
    """
    Xử lý tất cả các file JSON trong folder.
    """
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    removed_path = Path(removed_folder)
    
    # Tạo output folders
    output_path.mkdir(parents=True, exist_ok=True)
    removed_path.mkdir(parents=True, exist_ok=True)
    
    # Load industry categories
    print("📖 Đang đọc file industry categories...")
    industry_mapping = load_industry_categories(categories_file)
    print(f"✓ Đã load {len(industry_mapping)} industry keywords\n")
    
    # Tìm tất cả file JSON
    json_files = list(input_path.glob("*.json"))
    
    if not json_files:
        print(f"⚠️  Không tìm thấy file JSON nào trong {input_folder}")
        return
    
    print(f"{'='*70}")
    print(f"BẮT ĐẦU XỬ LÝ")
    print(f"{'='*70}")
    print(f"📂 Folder nguồn: {input_folder}")
    print(f"📂 Folder đích: {output_folder}")
    print(f"📊 Số file: {len(json_files)}")
    print(f"{'='*70}\n")
    
    results = []
    total_items = 0
    total_matched = 0
    total_removed = 0
    
    for json_file in sorted(json_files):
        print(f"📄 Đang xử lý: {json_file.name}")
        
        output_file = output_path / json_file.name
        removed_file = removed_path / f"removed_{json_file.name}"
        item_count, matched_count, removed_count = process_json_file(
            json_file, output_file, removed_file, industry_mapping
        )
        
        print(f"  ✓ Số phần tử: {item_count}")
        print(f"  ✓ Đã mapping: {matched_count}")
        if removed_count > 0:
            print(f"  🗑️  Đã loại bỏ: {removed_count} phần tử không hợp lệ")
        print()
        
        results.append({
            'file': json_file.name,
            'items': item_count,
            'matched': matched_count,
            'removed': removed_count
        })
        
        total_items += item_count
        total_matched += matched_count
        total_removed += removed_count
    
    # Báo cáo tổng kết
    print(f"{'='*70}")
    print(f"KẾT QUẢ TỔNG KẾT")
    print(f"{'='*70}\n")
    
    print(f"📋 Chi tiết:\n")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['file']}")
        print(f"   └─ Phần tử: {result['items']:,} | Matched: {result['matched']:,} | Removed: {result['removed']:,}")
    
    print(f"\n{'='*70}")
    print(f"✅ Tổng số phần tử: {total_items:,}")
    print(f"✅ Tổng số đã mapping: {total_matched:,} ({total_matched/total_items*100:.1f}%)" if total_items > 0 else "")
    if total_removed > 0:
        print(f"🗑️  Tổng số đã loại bỏ: {total_removed:,}")
    print(f"📁 Vị trí: {output_folder}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    # Cấu hình đường dẫn
    input_folder = r"d:\collect-data-gpt\data-gpt-04-02\merged_output-data-gpt-04-02"
    output_folder = r"d:\collect-data-gpt\data-gpt-04-02\mapping_output-data-gpt-04-02"
    removed_folder = r"d:\collect-data-gpt\data-gpt-04-02\removed_items"
    categories_file = r"d:\collect-data-gpt\industry-categories.json"
    
    print("\n🚀 CHƯƠNG TRÌNH MAPPING INDUSTRY CATEGORIES")
    print("="*70)
    
    process_all_files(input_folder, output_folder, removed_folder, categories_file)
    
    print("✨ Hoàn thành!")

import fitz  # PyMuPDF
import os
import sys

def xu_ly_pdf_tong_hop():
    # Đảm bảo tool tìm đúng file trong thư mục chứa nó (tránh lỗi file trống)
    if getattr(sys, 'frozen', False):
        curr_dir = os.path.dirname(sys.executable)
    else:
        curr_dir = os.path.dirname(os.path.abspath(__file__))
    
    output_folder = os.path.join(curr_dir, "KET_QUA_CUOI_CUNG")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Quét tất cả file PDF (hỗ trợ cả tên file tiếng Nhật và ký tự đặc biệt)
    all_files = [f for f in os.listdir(curr_dir) if f.lower().endswith(".pdf")]
    
    if not all_files:
        print("LỖI: Không tìm thấy file PDF nào để xử lý!")
        return

    # Sắp xếp để file A4 được xử lý trước, đảm bảo nối số trang chính xác
    all_files.sort(key=lambda x: "(A4)" not in x)

    page_counter = 1
    blue = (0, 0, 1)

    for filename in all_files:
        print(f"--- Đang xử lý: {filename} ---")
        doc = fitz.open(os.path.join(curr_dir, filename))
        new_doc = fitz.open() # Tạo file mới để thực hiện cơ chế Shrink (thu nhỏ)

        for page in doc:
            # 1. LOGIC XOAY: Nếu là file A4 và trang nằm ngang -> Xoay ngược chiều kim đồng hồ 90 độ
            if "(A4)" in filename and page.rect.width > page.rect.height:
                page.set_rotation((page.rotation + 90) % 360)
            
            # Lấy thông số sau khi xoay
            rect = page.rect
            w, h = rect.width, rect.height

            # 2. LOGIC SHRINK: Thu nhỏ nội dung 95% để tạo lề đẹp (như PDF-XChange)
            new_page = new_doc.new_page(width=w, height=h)
            # Vùng vẽ nội dung thu nhỏ: trống 5% lề dưới cho footer
            shrink_rect = fitz.Rect(w*0.02, h*0.01, w*0.98, h*0.95) 
            new_page.show_pdf_page(shrink_rect, doc, page.number)

            # 3. CHỌN VỊ TRÍ ĐÁNH SỐ (A, B, C) DỰA TRÊN SIZE THỰC TẾ
            if w < 610:  # A4 Dọc (Vị trí A)
                pos = fitz.Point(w - 50, h - 25)
                f_size = 11
            elif w < 900 and w < h:  # A3 Dọc (Vị trí B)
                pos = fitz.Point(w - 70, h - 35)
                f_size = 13
            elif w > 1100 and w > h:  # A3 Ngang (Vị trí C)
                pos = fitz.Point(w - 110, h - 50)
                f_size = 14
            else:  # Khổ lớn khác (Vị trí D - Tự động theo %)
                pos = fitz.Point(w * 0.94, h * 0.97)
                f_size = h * 0.015

            # 4. Ghi số trang căn lề phải
            new_page.insert_text(
                pos,
                f"Page {page_counter}",
                fontsize=f_size,
                fontname="helv",
                color=blue,
                align=fitz.TEXT_ALIGN_RIGHT,
                overlay=True
            )
            page_counter += 1

        output_path = os.path.join(output_folder, f"Fixed_{filename}")
        new_doc.save(output_path)
        new_doc.close()
        doc.close()

    print(f"\n[XONG] Kiểm tra thư mục: KET_QUA_CUOI_CUNG")

if __name__ == "__main__":
    xu_ly_pdf_tong_hop()

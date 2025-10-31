# ==============================================================
# 🔥 CHƯƠNG TRÌNH CHỈNH SỬA (TAMPER) FILE PDF ĐÃ KÝ
# 👨‍💻 Người thực hiện: Nguyễn Đình Tú – K58 – Đại học Thái Nguyên
# ==============================================================
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from pikepdf import Pdf
from pathlib import Path
from datetime import datetime
import sys, os

# === 🧭 CẤU HÌNH ĐƯỜNG DẪN ===
SIGNED_PDF = Path(r"F:\baitapthaycop\pdf\signed.pdf")     # File đã ký
TAMPERED_PDF = Path(r"F:\baitapthaycop\pdf\tampered_ndt.pdf")  # File đầu ra (đã chỉnh sửa)
OVERLAY_TEMP = Path(r"F:\baitapthaycop\pdf\overlay_ndt.pdf")   # File overlay tạm
LOG_FILE = Path(r"F:\baitapthaycop\pdf\tamper_log_ndt.txt")    # Ghi log thao tác

# === 🧹 DỌN FILE LOG CŨ ===
if LOG_FILE.exists():
    LOG_FILE.unlink()

def ghi_log(noi_dung):
    thoi_gian = datetime.now().strftime("%H:%M:%S")
    dong = f"[{thoi_gian}] {noi_dung}"
    print(dong)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(dong + "\n")

ghi_log("==============================================")
ghi_log("🔧 HỆ THỐNG TẠO FILE PDF BỊ CHỈNH SỬA (TAMPER TEST)")
ghi_log("👨‍💻 Tác giả: Nguyễn Đình Tú – K58 – Đại học Thái Nguyên")
ghi_log("==============================================")

# === 🧩 KIỂM TRA FILE NGUỒN ===
if not SIGNED_PDF.exists():
    ghi_log(f"❌ Không tìm thấy file PDF đã ký: {SIGNED_PDF}")
    sys.exit(1)
else:
    ghi_log(f"✅ Đã tìm thấy file PDF nguồn: {SIGNED_PDF}")

# === 🖋 CÀI FONT UNICODE (hoặc fallback Helvetica) ===
FONT_PATH = Path("C:/Windows/Fonts/arial.ttf")
FONT_NAME = "ArialUnicode"
if FONT_PATH.exists():
    try:
        pdfmetrics.registerFont(TTFont(FONT_NAME, str(FONT_PATH)))
        ghi_log("✅ Đã đăng ký font Unicode: ArialUnicode")
    except Exception:
        FONT_NAME = "Helvetica"
        ghi_log("⚠️ Không thể đăng ký font Unicode, dùng Helvetica thay thế.")
else:
    FONT_NAME = "Helvetica"
    ghi_log("⚠️ Không tìm thấy font Arial, dùng Helvetica.")

# === 📏 LẤY KÍCH THƯỚC TRANG GỐC ===
with Pdf.open(str(SIGNED_PDF)) as pdf_check:
    if len(pdf_check.pages) == 0:
        ghi_log("❌ File PDF nguồn không có trang nào.")
        sys.exit(1)
    mb = pdf_check.pages[0].MediaBox
    llx, lly, urx, ury = [float(x) for x in mb]
    page_w = urx - llx
    page_h = ury - lly
    ghi_log(f"📄 Kích thước trang: {page_w:.0f} x {page_h:.0f} điểm ảnh")

# === 🧱 TẠO FILE OVERLAY CHÈN NỘI DUNG ===
ghi_log("🧩 Đang tạo lớp overlay tạm thời...")
c = canvas.Canvas(str(OVERLAY_TEMP), pagesize=(page_w, page_h))
c.setFont(FONT_NAME, 14)
c.setFillColorRGB(1, 0, 0)

try:
    c.setFillAlpha(0.9)
except Exception:
    pass

# 🧠 Nội dung tùy chỉnh riêng của Nguyễn Đình Tú
noi_dung = "⚠️ Nguyễn Đình Tú – Thử nghiệm chỉnh sửa file PDF sau khi ký!"
x, y = 100, page_h - 120
c.drawString(x, y, noi_dung)

# 🕒 Thêm timestamp ở góc dưới
c.setFont(FONT_NAME, 9)
ts = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
c.drawRightString(page_w - 15*mm, 8*mm, f"Touched by NĐT at {ts}")

c.save()
ghi_log(f"✅ Đã tạo lớp overlay tạm: {OVERLAY_TEMP}")

# === 💥 GẮN OVERLAY VÀO FILE GỐC ===
ghi_log("🔧 Bắt đầu chèn overlay vào file PDF gốc...")
with Pdf.open(str(SIGNED_PDF)) as base_pdf:
    overlay = Pdf.open(str(OVERLAY_TEMP))
    for i, page in enumerate(base_pdf.pages):
        page.add_overlay(overlay.pages[0])
        ghi_log(f"  → Đã chèn overlay vào trang {i + 1}")

    base_pdf.save(str(TAMPERED_PDF))
    ghi_log(f"💾 Đã lưu file PDF bị chỉnh sửa: {TAMPERED_PDF}")

# === 🧹 DỌN FILE TẠM ===
try:
    OVERLAY_TEMP.unlink(missing_ok=True)
    ghi_log("🧹 Đã xóa file overlay tạm.")
except Exception as e:
    ghi_log(f"⚠️ Không thể xóa file overlay: {e}")

ghi_log("==============================================")
ghi_log("✅ QUÁ TRÌNH CHỈNH SỬA HOÀN TẤT.")
ghi_log("📘 Kết quả đã ghi tại: " + str(LOG_FILE))
ghi_log("👨‍💻 Nguyễn Đình Tú – K58 – Đại học ktcn Thái Nguyên")
ghi_log("==============================================")

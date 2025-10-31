# ==============================================
# sign_pdf.py - Ký số file PDF (phiên bản ổn định)
# Tác giả: Nguyễn Đức Dương
# ==============================================

from datetime import datetime
from pyhanko.sign import signers, fields
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign.fields import SigFieldSpec
from pyhanko.pdf_utils import images
from pyhanko.pdf_utils.layout import SimpleBoxLayoutRule, AxisAlignment, Margins
from pyhanko.pdf_utils.text import TextBoxStyle
from pyhanko.stamp.text import TextStampStyle
from pyhanko.sign.general import load_cert_from_pemder
from pyhanko_certvalidator import ValidationContext
from PyPDF2 import PdfReader, PdfWriter
import os

# ==== Cấu hình file & chứng chỉ ====
SRC_PDF = r"F:\baitapthaycop\pdf\original1.pdf"
SIGNED_PDF = r"F:\baitapthaycop\pdf\signed1.pdf"
PRIVATE_KEY = r"F:\baitapthaycop\keys\signer_key.pem"
CERT_PEM = r"F:\baitapthaycop\keys\signer_cert.pem"
SIGN_IMAGE = r"F:\baitapthaycop\tu.jpg"

print("=== KHỞI ĐỘNG QUY TRÌNH KÝ SỐ PDF ===")

# =====================================================
# BƯỚC 1: LÀM SẠCH FILE PDF (loại bỏ hybrid xref)
# =====================================================
def clean_pdf(input_path, output_path):
    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        print(f"✅ Đã làm sạch PDF: {output_path}")
    except Exception as e:
        print(f"⚠️ Lỗi khi làm sạch PDF: {e}")

CLEAN_PDF = SRC_PDF.replace(".pdf", "_clean.pdf")
if not os.path.exists(CLEAN_PDF):
    clean_pdf(SRC_PDF, CLEAN_PDF)
else:
    print("📄 File sạch đã tồn tại, bỏ qua bước làm sạch.")

# =====================================================
# BƯỚC 2: KHỞI TẠO ĐỐI TƯỢNG KÝ
# =====================================================
signer_obj = signers.SimpleSigner.load(PRIVATE_KEY, CERT_PEM)
trust_context = ValidationContext(trust_roots=[load_cert_from_pemder(CERT_PEM)])

# =====================================================
# BƯỚC 3: MỞ PDF (đã làm sạch) ĐỂ KÝ
# =====================================================
with open(CLEAN_PDF, "rb") as infile:
    pdf_writer = IncrementalPdfFileWriter(infile, strict=False)

    # === Xác định trang cuối ===
    try:
        page_tree = pdf_writer.root["/Pages"]
        total_pages = int(page_tree.get("/Count", 1))
    except Exception:
        total_pages = 1
    last_page_index = total_pages - 1
    print(f"📝 Tệp có {total_pages} trang, thêm chữ ký vào trang cuối ({last_page_index + 1}).")

    # === Tạo vùng chữ ký ===
    sig_field = SigFieldSpec(
        sig_field_name="DigitalSignField",
        box=(150, 50, 550, 150),
        on_page=last_page_index
    )
    fields.append_signature_field(pdf_writer, sig_field)
    print("🔖 Đã thêm vùng chữ ký vào PDF (AcroForm).")

    # === Thiết lập bố cục chữ ký ===
    img = images.PdfImage(SIGN_IMAGE)
    layout_img = SimpleBoxLayoutRule(
        x_align=AxisAlignment.ALIGN_MIN,
        y_align=AxisAlignment.ALIGN_MID,
        margins=Margins(right=15)
    )
    layout_text = SimpleBoxLayoutRule(
        x_align=AxisAlignment.ALIGN_MIN,
        y_align=AxisAlignment.ALIGN_MID,
        margins=Margins(left=200)
    )
    style_text = TextBoxStyle(font_size=12)

    # Thông tin chữ ký
    today = datetime.now().strftime("%d/%m/%Y %H:%M")
    signer_info = (
        "NGUYEN DINH TU\n"
        "LOP: K58KTP\n"
        "MSSV: K225480106067\n"
        f"Ngày ký: {today}"
    )

    style_stamp = TextStampStyle(
        stamp_text=signer_info,
        background=img,
        background_layout=layout_img,
        inner_content_layout=layout_text,
        text_box_style=style_text,
        border_width=1
    )

    # === Metadata chữ ký ===
    meta_data = signers.PdfSignatureMetadata(
        field_name="DigitalSignField",
        reason="Bài tập Chữ ký số - An toàn bảo mật thông tin",
        location="Thái Nguyên, Việt Nam",
        md_algorithm="sha256"
    )

    # === Thực hiện ký ===
    pdf_signer = signers.PdfSigner(
        signature_meta=meta_data,
        signer=signer_obj,
        stamp_style=style_stamp
    )

    with open(SIGNED_PDF, "wb") as outfile:
        pdf_signer.sign_pdf(pdf_writer, output=outfile)

print("✅ Hoàn tất ký số!")
print(f"Tệp đã lưu tại: {SIGNED_PDF}")
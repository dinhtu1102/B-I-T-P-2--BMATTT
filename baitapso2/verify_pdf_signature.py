# ======================================================
# 🔐 HỆ THỐNG XÁC THỰC CHỮ KÝ SỐ PDF – Nguyễn Đình Tú – K58
# ======================================================
import os, hashlib, datetime
from datetime import timezone, timedelta
from pyhanko.sign import validation
from pyhanko.sign.diff_analysis import ModificationLevel
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.keys import load_cert_from_pemder
from pyhanko_certvalidator import ValidationContext

# === 🧭 Đường dẫn cấu hình ===
PDF_FILE = r"F:\baitapthaycop\pdf\signed.pdf"
TRUST_CERT = r"F:\baitapthaycop\keys\signer_cert.pem"
LOG_FILE = r"F:\baitapthaycop\pdf\verify_result_tu.txt"

# === 🧾 Hàm ghi log có định dạng đẹp ===
def log(msg, symbol="•"):
    formatted = f"{datetime.datetime.now().strftime('%H:%M:%S')} | {symbol} {msg}"
    print(formatted)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(formatted + "\n")

# === 🧹 Dọn file log cũ (nếu có) ===
if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)

# === 🏁 BẮT ĐẦU QUÁ TRÌNH XÁC THỰC ===
log("==============================================", " ")
log("🔐 BẮT ĐẦU QUÁ TRÌNH XÁC THỰC CHỮ KÝ TRÊN PDF 🔐", " ")
log("==============================================", " ")
log(f"📄 Tệp PDF kiểm tra: {PDF_FILE}")
log(f"🔏 Chứng thư tin cậy: {TRUST_CERT}")
log(" ")

# === 🧩 Nạp chứng thư tin cậy ===
try:
    trusted_cert = load_cert_from_pemder(TRUST_CERT)
    vc = ValidationContext(trust_roots=[trusted_cert])
    log("✅ Nạp chứng thư tin cậy thành công.")
except Exception as e:
    log(f"❌ Lỗi khi tải chứng thư tin cậy: {e}")
    exit()

# === 📘 Mở PDF và phân tích chữ ký ===
try:
    with open(PDF_FILE, "rb") as f:
        reader = PdfFileReader(f, strict=False)
        sigs = reader.embedded_signatures

        if not sigs:
            log("❌ Không tìm thấy chữ ký nào trong tài liệu PDF.")
            exit()

        sig = sigs[0]
        field_name = sig.field_name or "Signature1"
        log(f"🖋 Phát hiện chữ ký trong trường: {field_name}")

        sig_obj = sig.sig_object
        contents_len = len(sig_obj.get('/Contents'))
        byte_range = sig_obj.get('/ByteRange')
        log(f"📦 Dung lượng dữ liệu chữ ký: {contents_len} byte")
        log(f"🧭 ByteRange: {byte_range}")

        # === 🧮 Tính lại hash SHA256 của vùng ký ===
        f.seek(0)
        pdf_data = f.read()
        br = list(byte_range)
        signed_data = pdf_data[br[0]:br[0]+br[1]] + pdf_data[br[2]:br[2]+br[3]]
        computed_hash = hashlib.sha256(signed_data).hexdigest()
        log(f"🔍 Hash SHA256 vùng ký: {computed_hash}")

        # === 🔎 Xác thực chữ ký bằng PyHanko ===
        try:
            result = validation.validate_pdf_signature(sig, vc)
        except Exception as e:
            log(f"⚠️ Không thể xác thực chữ ký: {e}")
            log("👉 Hãy thử mở và lưu lại file PDF bằng Adobe/Foxit rồi chạy lại.")
            exit()

        log(" ")
        log("==============================================", " ")
        log("🧩 KẾT QUẢ XÁC THỰC CHỮ KÝ:", "📋")
        log("----------------------------------------------", " ")

        log(result.pretty_print_details())

        # === 📜 Thông tin chứng thư người ký ===
        signer_cert = getattr(result, "signing_cert", None)
        if signer_cert:
            log(" ")
            log("👤 THÔNG TIN NGƯỜI KÝ:", " ")
            log(f" - Chủ thể: {signer_cert.subject.human_friendly}")
            sha1 = signer_cert.sha1_fingerprint.hex()
            sha256 = signer_cert.sha256_fingerprint.hex()
            log(f" - Dấu vân tay SHA1  : {sha1}")
            log(f" - Dấu vân tay SHA256: {sha256}")
        else:
            log("⚠️ Không thể đọc chứng thư người ký.")

        # === 🕒 Thời gian ký ===
        sign_time = getattr(result, "signer_reported_dt", None)
        if sign_time:
            vn_time = sign_time.astimezone(timezone(timedelta(hours=7)))
            log(f"🕐 Thời gian ký (giờ Việt Nam): {vn_time}")
        else:
            log("⚠️ Không có thông tin timestamp (tem thời gian).")

        # === 📄 Kiểm tra sửa đổi sau khi ký ===
        mod_level = getattr(result, "modification_level", None)
        if mod_level == ModificationLevel.NONE:
            log("✅ Tài liệu KHÔNG bị chỉnh sửa sau khi ký.")
        elif mod_level == ModificationLevel.FORM_FILLING:
            log("⚠️ Tài liệu có thay đổi nhỏ (điền form) sau khi ký.")
        else:
            log("❌ Phát hiện sửa đổi nội dung sau khi ký!")

        log(" ")
        log("==============================================", " ")
        if getattr(result, "bottom_line", False):
            log("🎯 KẾT LUẬN: CHỮ KÝ HỢP LỆ – FILE NGUYÊN VẸN.", "✅")
        else:
            log("🚫 KẾT LUẬN: CHỮ KÝ KHÔNG HỢP LỆ HOẶC FILE ĐÃ BỊ SỬA.", "❌")

except Exception as e:
    log(f"❌ Lỗi trong quá trình xác thực: {e}")

# === ✅ Kết thúc ===
log(" ")
log("==============================================", " ")
log("📘 Quá trình xác thực hoàn tất.")
log("👨‍💻 Người thực hiện: Nguyễn Đình Tú – K58 – Đại học ktcn Thái Nguyên")
log("📁 File log lưu tại: " + LOG_FILE)
log("==============================================", " ")

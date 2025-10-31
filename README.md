# B-I-T-P-2--BMATTT
Bài tập 2
HỌ TÊN Nguyễn Đình Tú 
MSSV k2254800106067 
LỚP K58.KTP.01
BÀI TẬP VỀ NHÀ SỐ 02 – MÔN: AN TOÀN VÀ BẢO MẬT THÔNG TIN

I. PHÂN TÍCH YÊU CẦU TỔNG QUAN
1. Mục tiêu
Bài tập yêu cầu sinh viên tìm hiểu lý thuyết và thực hành về chữ ký số trong tệp PDF, bao gồm:
•	Hiểu rõ cấu trúc của file PDF liên quan đến chữ ký số (Signature Field, Signature Dictionary, ByteRange, Contents, v.v.).
•	Thực hiện tạo và xác thực chữ ký số trong PDF bằng các công cụ như OpenSSL hoặc PyPDF/PyPDF2.
•	Viết báo cáo ngắn (không quá 6 trang) mô tả quy trình, cấu trúc và rủi ro bảo mật liên quan đến chữ ký số.
•	Nộp mã nguồn kèm các tệp minh họa: original.pdf, signed.pdf, tampered.pdf.
II. CẤU TRÚC PDF LIÊN QUAN ĐẾN CHỮ KÝ SỐ
1. Tóm tắt lý thuyết
Một tệp PDF được tổ chức theo dạng các đối tượng (objects) có liên kết chéo (cross-reference). Khi nhúng chữ ký số, PDF không thay đổi toàn bộ nội dung mà chỉ thêm incremental update — nghĩa là phần chữ ký được chèn vào phần mở rộng, giúp giữ nguyên dữ liệu gốc và dễ kiểm tra tính toàn vẹn.
Các thành phần quan trọng liên quan đến chữ ký số bao gồm:
•	Catalog: Là đối tượng gốc của tài liệu PDF, trỏ đến các phần chính như cây trang (/Pages) và biểu mẫu (/AcroForm). Catalog giống như “điểm vào” của toàn bộ cấu trúc PDF.
•	Pages Tree: Là cây cấu trúc quản lý danh sách các trang trong tài liệu. Mỗi trang sẽ là một Page Object riêng biệt.
•	Page Object: Đại diện cho từng trang cụ thể, chứa thông tin về kích thước, tài nguyên, nội dung và các trường (fields) trên trang đó.
•	Resources: Bao gồm các tài nguyên được trang sử dụng, chẳng hạn như phông chữ (fonts), hình ảnh, biểu mẫu con (XObject), hoặc các trường biểu mẫu (Form Fields).
•	Content Streams: Là dữ liệu nội dung của trang, mô tả văn bản, hình vẽ, đường nét hoặc vùng ký.
•	AcroForm: Là phần mô tả các biểu mẫu trong PDF (PDF Forms). AcroForm chứa danh sách các trường (Fields), trong đó có trường chữ ký số (Signature Field).
•	Signature Field (Widget Annotation): Là một vùng hiển thị trên trang cho phép người dùng ký số. Vùng này liên kết với Signature Dictionary để lưu dữ liệu chữ ký.
•	Signature Dictionary (/Sig): Là nơi lưu trữ các thông tin quan trọng của chữ ký, bao gồm:
o	/Type /Sig: Xác định đây là đối tượng chữ ký.
o	/Filter và /SubFilter: Chỉ định bộ lọc và định dạng (thường là Adobe.PPKLite và adbe.pkcs7.detached).
o	/ByteRange: Xác định vùng dữ liệu được ký, loại trừ phần chứa chữ ký.
o	/Contents: Lưu chữ ký số (PKCS#7/CMS) ở dạng hex hoặc nhị phân.
o	/M: Thời điểm ký (định dạng text).
o	/Reference: Liên kết đến các đối tượng bổ sung (như DSS, timestamp, v.v.).
•	/ByteRange: Là mảng xác định các đoạn byte của tệp được bao gồm trong phép băm. Toàn bộ nội dung PDF, trừ vùng /Contents, sẽ được dùng để tính hash.
•	/Contents: Là vùng chứa giá trị chữ ký số PKCS#7 (còn gọi là CMS – Cryptographic Message Syntax), thường lưu dưới dạng mã hex.
•	Incremental Update: PDF cho phép cập nhật từng phần mà không ghi đè nội dung cũ. Mỗi lần ký mới hoặc thay đổi đều được thêm như một phần incremental update, giúp phát hiện mọi thay đổi sau khi ký.
•	DSS (Document Security Store): Theo chuẩn PAdES (ETSI EN 319 142), đây là vùng lưu trữ thông tin phục vụ xác minh lâu dài như chứng thư số, OCSP, CRL, và timestamp.
2. Sơ đồ cấu trúc đối tượng PDF có chữ ký
Catalog
 ├── Pages
 │     └── Page → /Contents
 │
 └── AcroForm
       └── Fields
             └── SignatureField (Widget)
                   └── Signature Dictionary (/Sig)
                         ├── /Type /Sig
                         ├── /Filter /SubFilter
                         ├── /ByteRange
                         ├── /Contents
                         ├── /M (Time)
                         └── /Reference (DSS, Timestamp)
Sơ đồ này minh họa mối quan hệ giữa các đối tượng trong PDF. Catalog là gốc, từ đó dẫn tới các phần tử chứa chữ ký trong AcroForm và Signature Dictionary.
III. THỜI GIAN KÝ ĐƯỢC LƯU Ở ĐÂU
Trong PDF, thông tin về thời gian ký có thể xuất hiện ở nhiều vị trí khác nhau, tùy theo mức độ tuân thủ chuẩn và độ tin cậy của chữ ký. Các vị trí chính bao gồm:
•	1. Thuộc tính /M trong Signature Dictionary:
Là giá trị text ghi lại thời điểm phần mềm ký thực hiện ký, ví dụ:
D:20251029113000+07'00'
Tuy nhiên, đây chỉ là thông tin được người ký hoặc phần mềm ghi lại, không có giá trị pháp lý, có thể bị chỉnh sửa.
•	2. Trường signingTime trong PKCS#7/CMS:
Là thuộc tính trong phần dữ liệu PKCS#7, ghi lại thời điểm tạo chữ ký. Tuy nhiên, giá trị này cũng không được đảm bảo độ tin cậy vì không được xác nhận bởi bên thứ ba.
•	3. Timestamp token (RFC 3161):
Là dấu thời gian điện tử được ký bởi TSA (Time Stamping Authority). Token này chứng minh rằng dữ liệu đã tồn tại tại thời điểm xác định, có giá trị pháp lý cao và tuân thủ chuẩn RFC 3161. Đây là phương pháp đáng tin cậy nhất để xác minh thời điểm ký.
•	4. Document Timestamp Object (PAdES):
Trong các tài liệu PDF tuân thủ chuẩn PAdES (PDF Advanced Electronic Signatures), dấu thời gian có thể được lưu riêng dưới dạng “Document Timestamp”, độc lập với chữ ký người dùng.
•	5. DSS (Document Security Store):
Ngoài chứng thư, DSS cũng có thể lưu thông tin timestamp, OCSP và CRL phục vụ xác minh lâu dài (LTV – Long Term Validation).
So sánh /M và timestamp RFC3161:
•	/M chỉ là chuỗi văn bản do phần mềm ký chèn vào, độ tin cậy thấp, không có xác nhận từ bên thứ ba.
•	Timestamp RFC3161 là token được ký bởi TSA, có giá trị pháp lý, định dạng chuẩn ASN.1 DER, lưu trong cấu trúc PKCS#7, và được chuẩn hóa trong PAdES.
•	/M tuân theo chuẩn PDF 1.7, trong khi timestamp token tuân theo RFC 3161 và ETSI EN 319 142.
IV. CÁC BƯỚC TẠO CHỮ KÝ SỐ TRONG PDF (ĐÃ CÓ PRIVATE KEY RSA)
Quy trình thực hiện chi tiết
1.	Chuẩn bị file PDF gốc
o	Tạo hoặc sử dụng một file PDF chưa ký (ví dụ original.pdf).
o	Đây là nội dung ban đầu sẽ được bảo vệ bằng chữ ký số.
2.	Tạo vùng chữ ký (Signature Field)
o	Dùng thư viện như PyPDF, iText7, hoặc pdf-lib để thêm một vùng chữ ký (/SigField) vào AcroForm.
o	Vùng này có thể hiển thị trên trang hoặc ẩn.
3.	Xác định /ByteRange
o	Xác định hai vùng byte trong file PDF sẽ được dùng để tính hash, loại trừ phần /Contents (chứa chữ ký).
o	/ByteRange thường có dạng [0, start, end, total_size - end].
4.	Tính giá trị băm (Hash)
o	Dùng thuật toán SHA-256 hoặc SHA-512 để băm toàn bộ vùng /ByteRange.
o	Kết quả hash sẽ là dữ liệu đầu vào cho quá trình ký RSA.
5.	Tạo chữ ký PKCS#7 (CMS Detached)
o	Dùng công cụ như OpenSSL hoặc thư viện cryptography trong Python để tạo cấu trúc PKCS#7/CMS detached.
o	Bao gồm các trường:
	messageDigest (giá trị hash đã tính).
	signingTime.
	contentType.
	Chuỗi chứng chỉ (Certificate Chain).
o	Tùy chọn thêm timestamp token (RFC3161) để xác nhận thời gian ký.
6.	Nhúng chữ ký vào /Contents
o	Chèn dữ liệu PKCS#7 (ở dạng DER hoặc mã hex) vào vùng /Contents trong Signature Dictionary.
o	Cần đảm bảo độ dài /Contents đúng với vùng dự phòng (thường 8192 byte).
7.	Ghi incremental update
o	Lưu file PDF mới dưới dạng incremental update, sinh ra file signed.pdf.
o	Incremental update đảm bảo file cũ không bị ghi đè, giúp kiểm chứng chữ ký dễ dàng.
8.	(Tùy chọn) Cập nhật DSS cho PAdES-LTV
o	Thêm DSS chứa chứng thư, OCSP, CRL, và timestamp để phục vụ xác minh lâu dài.
o	File sau bước này gọi là PAdES-LTV compliant PDF.
V. CÁC BƯỚC XÁC THỰC CHỮ KÝ TRÊN FILE PDF ĐÃ KÝ
Sau khi tài liệu PDF đã được ký số, quá trình xác thực chữ ký có nhiệm vụ đảm bảo rằng:
•	Nội dung tài liệu không bị sửa đổi kể từ khi ký.
•	Chữ ký được tạo bằng khóa riêng hợp lệ và chứng thư số đáng tin cậy.
•	Thời điểm ký được chứng thực bởi bên thứ ba (nếu có timestamp).
•	Chữ ký vẫn còn hợp lệ tại thời điểm xác minh.
Dưới đây là quy trình xác thực chữ ký số trong file PDF:
1. Đọc Signature Dictionary
Bước đầu tiên là đọc và phân tích đối tượng chữ ký trong PDF.
Từ Catalog, phần mềm sẽ truy cập đến /AcroForm → /Fields → /SigField → /SigDict.
Trong Signature Dictionary, cần trích xuất các thuộc tính chính:
•	/Contents: vùng chứa dữ liệu chữ ký PKCS#7 (CMS Detached).
•	/ByteRange: mảng byte xác định các vùng dữ liệu được ký (loại trừ vùng chứa chữ ký).
•	/SubFilter: chỉ định định dạng chữ ký (ví dụ adbe.pkcs7.detached hoặc ETSI.CAdES.detached).
Các thông tin này sẽ được dùng làm cơ sở để tính toán hash và xác thực dữ liệu.
2. Tách và phân tích cấu trúc PKCS#7
Nội dung trong /Contents được lưu ở dạng PKCS#7 (hoặc CMS) — đây là chuẩn ký điện tử theo mô hình Cryptographic Message Syntax.
Bước này thực hiện:
•	Giải mã vùng /Contents (nếu ở dạng hex, cần chuyển về dạng nhị phân).
•	Kiểm tra định dạng của gói tin PKCS#7:
o	Kiểu dữ liệu phải là SignedData.
o	Bên trong chứa các phần tử: signerInfos, certificates, digestAlgorithms, encapContentInfo, v.v.
•	Nếu có trường signingTime, ghi nhận thời gian ký được phần mềm ghi vào.
Nếu cấu trúc PKCS#7 không hợp lệ hoặc không tuân theo chuẩn, chữ ký được coi là sai định dạng.
3. Tính giá trị băm (hash) và so sánh với messageDigest
Dựa vào thông tin /ByteRange, phần mềm sẽ:
•	Đọc toàn bộ dữ liệu trong hai vùng byte được chỉ định (bỏ qua vùng /Contents).
•	Tính toán giá trị băm (SHA-256 hoặc SHA-512) trên các vùng dữ liệu đó.
•	Trích xuất giá trị messageDigest bên trong PKCS#7.
•	So sánh kết quả băm mới tính với messageDigest:
o	Nếu trùng khớp → nội dung PDF không bị thay đổi.
o	Nếu khác → file đã bị sửa đổi sau khi ký, chữ ký bị vô hiệu.
4. Xác minh chữ ký bằng public key trong chứng thư số
Phần mềm sẽ sử dụng public key nằm trong chứng chỉ (certificate) của người ký để xác minh tính hợp lệ của chữ ký RSA:
•	Giải mã chữ ký trong trường signatureValue bằng public key.
•	So sánh kết quả giải mã với giá trị hash ban đầu.
•	Nếu trùng khớp, chứng minh chữ ký được tạo từ private key tương ứng và chưa bị thay đổi.
Trong trường hợp sử dụng RSA-PSS, cần xác minh theo chuẩn padding tương ứng (RSASSA-PSS).
5. Kiểm tra chuỗi chứng chỉ (Certificate Chain Validation)
Sau khi xác minh chữ ký thành công, cần kiểm tra độ tin cậy của chứng chỉ:
•	Xây dựng chuỗi chứng chỉ (Certificate Chain) từ chứng chỉ người ký đến Root CA.
•	Xác nhận rằng tất cả các chứng chỉ trung gian đều hợp lệ, không hết hạn, không bị thu hồi.
•	Xác minh rằng Root CA thuộc danh sách tin cậy (Trusted Root Store) của hệ thống hoặc phần mềm kiểm tra.
Nếu bất kỳ chứng chỉ nào trong chuỗi không hợp lệ, chữ ký không được coi là đáng tin cậy.
6. Kiểm tra trạng thái thu hồi (OCSP và CRL)
Để đảm bảo chứng chỉ vẫn hợp lệ tại thời điểm ký, phần mềm tiến hành:
•	OCSP (Online Certificate Status Protocol): Gửi truy vấn trực tiếp đến máy chủ OCSP của CA để kiểm tra tình trạng chứng chỉ.
•	CRL (Certificate Revocation List): Tải danh sách chứng chỉ bị thu hồi từ CA và đối chiếu xem chứng chỉ của người ký có nằm trong danh sách này không.
Nếu chứng chỉ bị thu hồi hoặc không thể xác minh trạng thái, chữ ký sẽ bị đánh dấu là “không hợp lệ”.
7. Kiểm tra timestamp token (nếu có)
Nếu trong chữ ký có kèm timestamp token theo chuẩn RFC 3161, phần mềm cần:
•	Giải mã token để lấy thời điểm ký (genTime).
•	Xác minh token được ký bởi một TSA (Time Stamping Authority) đáng tin cậy.
•	So sánh genTime với thời gian hết hạn của chứng chỉ ký:
o	Nếu thời điểm ký nằm trong thời gian chứng chỉ còn hiệu lực → chữ ký hợp lệ.
o	Nếu timestamp không hợp lệ hoặc TSA không đáng tin cậy → chữ ký không có giá trị pháp lý.
Timestamp giúp chứng minh rằng tài liệu đã tồn tại tại thời điểm cụ thể, ngay cả khi chứng chỉ sau đó bị thu hồi.
8. Kiểm tra incremental update để phát hiện sửa đổi
PDF lưu trữ các thay đổi dưới dạng incremental updates.
Khi kiểm tra:
•	So sánh offset cuối của vùng /ByteRange với vị trí byte thực tế của phần /Contents.
•	Nếu có thêm dữ liệu hoặc update sau phần chữ ký, phần mềm sẽ phát hiện “tài liệu đã bị sửa đổi sau khi ký”.
•	Một file “tampered.pdf” (cố tình bị sửa đổi) sẽ không còn trùng khớp giá trị hash và sẽ bị phát hiện ở bước này.
Bước này rất quan trọng vì nó chứng minh tính toàn vẹn của tài liệu sau khi ký.
9. Kết quả xác thực
Nếu tất cả các bước trên (1–8) đều đạt:
•	Hash trùng khớp.
•	Chữ ký hợp lệ.
•	Chuỗi chứng chỉ tin cậy.
•	Không bị thu hồi.
•	Timestamp hợp lệ.
→ File PDF được xem là ký hợp lệ và nguyên vẹn.
Ngược lại, nếu một trong các bước thất bại, file được xem là chữ ký không hợp lệ hoặc tài liệu đã bị can thiệp.


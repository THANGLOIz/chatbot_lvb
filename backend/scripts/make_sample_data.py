"""Tạo bộ dữ liệu MẪU (hư cấu) để test backend trước khi nạp dữ liệu thật.
Mọi tên người, số điện thoại, số liệu trong đây đều là GIẢ — chỉ dùng để kiểm thử.
Chạy:  python -m scripts.make_sample_data
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE_VI = "> ⚠️ DỮ LIỆU MẪU (hư cấu) — chỉ dùng để kiểm thử hệ thống RAG.\n\n"

# ======================= PUBLIC (mọi nhân viên) =======================
GIOI_THIEU_VI = NOTE_VI + """# Giới thiệu Ngân hàng Liên doanh Lào - Việt (LVB)

## Tổng quan
Ngân hàng Liên doanh Lào - Việt (Lao-Viet Bank, viết tắt LVB) là ngân hàng liên doanh giữa BCEL (Lào) và BIDV (Việt Nam), trụ sở chính đặt tại thủ đô Viêng Chăn, CHDCND Lào. Website: laovietbank.com.la.

## Ban lãnh đạo (tên mẫu)
- Chủ tịch Hội đồng quản trị: ông Nguyễn Văn Mẫu.
- Tổng giám đốc: bà Somsy Vongmẫu.
- Phó Tổng giám đốc phụ trách khối Công nghệ: ông Khamla Mẫu.

## Sản phẩm chính
Ngân hàng cung cấp tiền gửi tiết kiệm bằng LAK, USD, THB; thẻ ghi nợ; dịch vụ ngân hàng số LVBDigiBank; chuyển tiền quốc tế; cho vay cá nhân và doanh nghiệp.

## Giờ làm việc
Các phòng giao dịch làm việc từ thứ Hai đến thứ Sáu, 08:00 - 16:00. Tổng đài hỗ trợ khách hàng (số mẫu): 1556.
"""

ABOUT_EN = NOTE_VI.replace("DỮ LIỆU MẪU (hư cấu) — chỉ dùng để kiểm thử hệ thống RAG.", "SAMPLE (fictional) DATA - for RAG system testing only.") + """# About Lao-Viet Bank (LVB)

## Overview
Lao-Viet Bank (LVB) is a joint-venture bank between BCEL (Laos) and BIDV (Vietnam). Its head office is in Vientiane, Lao PDR.

## Leadership (sample names)
- Chairman of the Board: Mr. Nguyen Van Mau.
- Chief Executive Officer: Ms. Somsy Vongmau.
- Deputy CEO for Technology: Mr. Khamla Mau.

## Working hours
Branches are open Monday to Friday, 08:00 to 16:00. Customer care hotline (sample number): 1556.

## Digital banking
LVBDigiBank lets customers check balances, transfer money and pay bills. A transfer above 50,000,000 LAK requires OTP confirmation.
"""

LVB_LO = """[ຂໍ້ມູນຕົວຢ່າງ - ໃຊ້ເພື່ອທົດສອບລະບົບເທົ່ານັ້ນ]

ທະນາຄານຮ່ວມທຸລະກິດ ລາວ-ຫວຽດ (LVB) ເປັນທະນາຄານຮ່ວມທຶນລະຫວ່າງ ທະນາຄານການຄ້າຕ່າງປະເທດລາວ (BCEL) ແລະ ທະນາຄານ BIDV ຂອງຫວຽດນາມ. ສຳນັກງານໃຫຍ່ຕັ້ງຢູ່ນະຄອນຫຼວງວຽງຈັນ.

ປະທານສະພາບໍລິຫານ: ທ່ານ ເງວຽນ ວັນ ມາວ (ຊື່ຕົວຢ່າງ).

ເວລາເຮັດວຽກ: ວັນຈັນ ຫາ ວັນສຸກ, ເວລາ 08:00 ຫາ 16:00.

ບໍລິການທະນາຄານດິຈິຕອນ LVBDigiBank ຊ່ວຍໃຫ້ລູກຄ້າກວດຍອດເງິນ, ໂອນເງິນ ແລະ ຈ່າຍບິນໄດ້.
"""

LAI_SUAT_CSV = """Kỳ hạn,Lãi suất LAK (%/năm),Lãi suất USD (%/năm),Lãi suất THB (%/năm)
1 tháng,3.20,1.50,1.50
3 tháng,3.20,3.00,3.00
6 tháng,4.02,3.50,3.50
9 tháng,5.72,3.85,4.00
12 tháng,5.72,4.50,4.00
18 tháng,6.60,5.25,4.25
24 tháng,6.84,5.50,4.50
36 tháng,6.90,6.00,4.50
"""

TY_GIA = {
    "ngay_ap_dung": "2026-12-01 (mẫu)",
    "ty_gia": [
        {"ma_tien": "USD", "mua": 21500, "ban": 21650, "don_vi": "LAK"},
        {"ma_tien": "THB", "mua": 600, "ban": 625, "don_vi": "LAK"},
        {"ma_tien": "VND", "mua": 0.83, "ban": 0.87, "don_vi": "LAK"},
        {"ma_tien": "EUR", "mua": 23800, "ban": 24100, "don_vi": "LAK"},
    ],
    "ghi_chu": "Tỷ giá mẫu để test, không phải tỷ giá thật.",
}

SAN_PHAM_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Sản phẩm & dịch vụ LVB (mẫu)</title>
<script>var x = 1;</script></head><body>
<nav>Trang chủ | Liên hệ</nav>
<h1>Sản phẩm và dịch vụ cá nhân</h1>
<h2>Thẻ ghi nợ LVB Debit</h2>
<p>Thẻ ghi nợ nội địa dùng rút tiền tại ATM và thanh toán POS. Phí phát hành thẻ lần đầu: 50.000 LAK.</p>
<h2>Vay tiêu dùng</h2>
<p>Khách hàng cá nhân có thu nhập ổn định có thể vay tối đa 500.000.000 LAK, kỳ hạn tối đa 60 tháng.</p>
<ul><li>Hồ sơ gồm CMND/hộ chiếu, hợp đồng lao động và sao kê lương 3 tháng.</li><li>Thời gian xét duyệt: 3 ngày làm việc.</li></ul>
<h2>Bảng hạn mức giao dịch</h2>
<table><tr><th>Kênh</th><th>Hạn mức mỗi giao dịch</th><th>Hạn mức mỗi ngày</th></tr>
<tr><td>LVBDigiBank</td><td>50.000.000 LAK</td><td>200.000.000 LAK</td></tr>
<tr><td>ATM</td><td>5.000.000 LAK</td><td>20.000.000 LAK</td></tr></table>
<footer>© LVB</footer></body></html>
"""

PHI_ROWS = [
    ["Dịch vụ", "Phí", "Ghi chú"],
    ["Phí duy trì tài khoản", "10.000 LAK/tháng", "Miễn phí nếu số dư bình quân trên 1.000.000 LAK"],
    ["Chuyển khoản cùng hệ thống", "Miễn phí", "Qua LVBDigiBank"],
    ["Chuyển khoản liên ngân hàng", "0,03% (tối thiểu 5.000 LAK)", "Trong nước"],
    ["Rút tiền ATM khác ngân hàng", "3.000 LAK/giao dịch", ""],
    ["Chuyển tiền quốc tế", "0,2% (tối thiểu 20 USD)", "Chưa gồm phí ngân hàng trung gian"],
    ["Cấp lại thẻ bị mất", "30.000 LAK", "Sau khi khóa thẻ"],
]

# ======================= INTERNAL =======================
QUY_TRINH_KYC = NOTE_VI + """# Quy trình KYC khi mở tài khoản cá nhân

## Bước 1: Tiếp nhận hồ sơ
Giao dịch viên kiểm tra giấy tờ tùy thân (CCCD/hộ chiếu), ảnh chân dung, địa chỉ cư trú.

## Bước 2: Đối chiếu danh sách cảnh báo
Nhập thông tin vào hệ thống kiểm tra danh sách trừng phạt/PEP. Nếu trùng khớp, chuyển ngay cho bộ phận Tuân thủ, không mở tài khoản.

## Bước 3: Phê duyệt
Trưởng phòng giao dịch phê duyệt trong vòng 1 ngày làm việc. Tài khoản mở với hạn mức tối đa 20.000.000 LAK/ngày cho đến khi hoàn tất xác minh địa chỉ.

## Lưu ý
Không được lưu ảnh giấy tờ khách hàng trên máy cá nhân hay gửi qua ứng dụng nhắn tin.
"""

LIEN_HE_CSV = """Phòng ban,Trưởng phòng,Số nội bộ,Email
Công nghệ thông tin,Khamla Mẫu,2101,it@lvb.example
Tuân thủ,Bounmy Mẫu,2205,compliance@lvb.example
Khách hàng cá nhân,Lê Thị Mẫu,2310,retail@lvb.example
Nhân sự,Trần Văn Mẫu,2400,hr@lvb.example
"""

# ======================= HR =======================
NHAN_SU_ROWS = [
    ["Mã NV", "Họ tên", "Phòng ban", "Chức vụ", "Ngày vào làm", "Bậc lương", "Số điện thoại"],
    ["NV001", "Somsy Vongmẫu", "Ban điều hành", "Tổng giám đốc", "2015-03-01", "L1", "020-5550-0001"],
    ["NV014", "Khamla Mẫu", "Công nghệ thông tin", "Phó Tổng giám đốc", "2017-06-15", "L2", "020-5550-0014"],
    ["NV052", "Lê Thị Mẫu", "Khách hàng cá nhân", "Trưởng phòng", "2019-09-01", "M3", "020-5550-0052"],
    ["NV107", "Phommasan Mẫu", "Công nghệ thông tin", "Kỹ sư phần mềm", "2023-02-20", "S2", "020-5550-0107"],
    ["NV131", "Trần Minh Mẫu", "Giao dịch", "Giao dịch viên", "2024-07-08", "S1", "020-5550-0131"],
]

# ======================= CUSTOMERS =======================
KHACH_HANG_CSV = """Mã KH,Họ tên,Loại KH,Số điện thoại,Sản phẩm đang dùng,Số dư (LAK),Trạng thái KYC
KH0001,Bounthavy Mẫu,Cá nhân,020-5551-0001,Tiết kiệm 12 tháng + LVB Debit,85000000,Đã xác minh
KH0002,Nguyễn Thị Mẫu,Cá nhân,020-5551-0002,Vay tiêu dùng 200 triệu LAK,12500000,Đã xác minh
KH0003,Công ty TNHH Mẫu Lào,Doanh nghiệp,021-555-0003,Tài khoản thanh toán + chuyển tiền quốc tế,1250000000,Chờ bổ sung hồ sơ
KH0004,Vilay Mẫu,Cá nhân,020-5551-0004,LVBDigiBank,3200000,Đã xác minh
"""

KHIEU_NAI = [
    {"ma": "KN-2026-001", "ma_kh": "KH0002", "ngay": "2026-11-03", "noi_dung": "Khách phản ánh bị trừ phí duy trì tài khoản dù số dư trên 1.000.000 LAK.", "trang_thai": "Đã xử lý - hoàn phí 10.000 LAK"},
    {"ma": "KN-2026-002", "ma_kh": "KH0004", "ngay": "2026-11-18", "noi_dung": "Chuyển khoản qua LVBDigiBank bị treo, chưa nhận được OTP.", "trang_thai": "Đang xử lý - chuyển bộ phận IT"},
]


def write(p: Path, content: str | bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8")


def make_xlsx(path: Path, sheets: dict[str, list[list]]) -> None:
    from openpyxl import Workbook

    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def make_docx(path: Path, title: str, blocks: list) -> None:
    from docx import Document

    d = Document()
    d.add_heading(title, level=0)
    for kind, val in blocks:
        if kind == "h":
            d.add_heading(val, level=1)
        elif kind == "h2":
            d.add_heading(val, level=2)
        elif kind == "p":
            d.add_paragraph(val)
        elif kind == "t":
            t = d.add_table(rows=len(val), cols=len(val[0]))
            for i, row in enumerate(val):
                for j, cell in enumerate(row):
                    t.cell(i, j).text = str(cell)
    path.parent.mkdir(parents=True, exist_ok=True)
    d.save(path)


def make_pdf(path: Path, title: str, pages: list[list[str]]) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas

    font = "Helvetica"
    for cand in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/Library/Fonts/Arial.ttf"):
        if Path(cand).exists():
            pdfmetrics.registerFont(TTFont("Body", cand))
            font = "Body"
            break
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), pagesize=A4)
    for lines in pages:
        c.setFont(font, 16)
        c.drawString(50, 800, title)
        c.setFont(font, 11)
        y = 770
        for ln in lines:
            c.drawString(50, y, ln)
            y -= 18
        c.showPage()
    c.save()


def make_pptx(path: Path, slides: list[tuple[str, list[str], str]]) -> None:
    from pptx import Presentation

    prs = Presentation()
    for title, bullets, notes in slides:
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        tf = s.placeholders[1].text_frame
        tf.text = bullets[0]
        for b in bullets[1:]:
            tf.add_paragraph().text = b
        if notes:
            s.notes_slide.notes_text_frame.text = notes
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data"))
    ap.add_argument("--no-users", action="store_true")
    a = ap.parse_args()
    d = Path(a.out)

    # public
    write(d / "public/gioi_thieu_lvb_vi.md", GIOI_THIEU_VI)
    write(d / "public/about_lvb_en.md", ABOUT_EN)
    write(d / "public/lvb_lo.txt", LVB_LO)
    write(d / "public/lai_suat_tiet_kiem.csv", LAI_SUAT_CSV)
    write(d / "public/ty_gia.json", json.dumps(TY_GIA, ensure_ascii=False, indent=2))
    write(d / "public/san_pham_dich_vu.html", SAN_PHAM_HTML)
    make_xlsx(d / "public/bieu_phi_dich_vu.xlsx", {"Biểu phí": PHI_ROWS})
    make_docx(d / "public/huong_dan_lvb_digibank.docx", "Hướng dẫn sử dụng LVBDigiBank (mẫu)", [
        ("h", "Đăng ký dịch vụ"),
        ("p", "Khách hàng đăng ký LVBDigiBank tại quầy hoặc tải ứng dụng LVBDigiBank trên điện thoại, nhập số tài khoản và số điện thoại đã đăng ký để nhận mã kích hoạt."),
        ("h", "Quên mật khẩu"),
        ("p", "Chọn 'Quên mật khẩu' trên màn hình đăng nhập, nhập số điện thoại và mã OTP gửi qua SMS. Sau 5 lần nhập sai OTP, tài khoản bị khóa 24 giờ."),
        ("h", "Hạn mức giao dịch"),
        ("t", [["Loại giao dịch", "Hạn mức/lần", "Hạn mức/ngày"], ["Chuyển nội bộ", "50.000.000 LAK", "200.000.000 LAK"], ["Chuyển liên ngân hàng", "30.000.000 LAK", "100.000.000 LAK"]]),
    ])
    make_pdf(d / "public/chinh_sach_the.pdf", "Chính sách thẻ LVB Debit (mẫu)", [
        ["1. Điều kiện phát hành: cá nhân từ 18 tuổi, có tài khoản thanh toán tại LVB.",
         "2. Phí phát hành lần đầu 50.000 LAK; phí thường niên 60.000 LAK/năm.",
         "3. Thời hạn hiệu lực của thẻ: 5 năm kể từ ngày phát hành."],
        ["4. Khi mất thẻ: gọi tổng đài 1556 để khóa thẻ ngay, sau đó đến quầy làm thủ tục cấp lại.",
         "5. Thời gian cấp lại thẻ: 5 ngày làm việc. Phí cấp lại: 30.000 LAK."],
    ])

    # internal
    write(d / "internal/quy_trinh_kyc.md", QUY_TRINH_KYC)
    write(d / "internal/lien_he_phong_ban.csv", LIEN_HE_CSV)
    make_pptx(d / "internal/dao_tao_san_pham_the.pptx", [
        ("Đào tạo: Sản phẩm thẻ", ["Thẻ LVB Debit dành cho cá nhân", "Hạn mức rút ATM 5.000.000 LAK/lần"], "Nhấn mạnh việc kiểm tra KYC trước khi phát hành thẻ."),
        ("Xử lý thẻ bị nuốt tại ATM", ["Ghi nhận mã ATM và thời gian", "Chuyển phòng Thẻ trong 1 ngày làm việc"], ""),
    ])

    # hr
    make_xlsx(d / "hr/nhan_su.xlsx", {"Danh sách nhân viên": NHAN_SU_ROWS})
    make_docx(d / "hr/quy_che_nghi_phep.docx", "Quy chế nghỉ phép (mẫu)", [
        ("h", "Nghỉ phép năm"),
        ("p", "Nhân viên được nghỉ phép năm 15 ngày làm việc. Cứ mỗi 5 năm thâm niên được cộng thêm 1 ngày."),
        ("h", "Nghỉ ốm"),
        ("p", "Nghỉ ốm từ 3 ngày liên tiếp phải nộp giấy xác nhận của cơ sở y tế."),
    ])

    # customers
    write(d / "customers/khach_hang.csv", KHACH_HANG_CSV)
    write(d / "customers/khieu_nai.json", json.dumps(KHIEU_NAI, ensure_ascii=False, indent=2))

    if not a.no_users:
        from app import auth
        from app.config import get_settings

        uf = get_settings().users_file
        for u, pw, role, name in [
            ("nhanvien", "nhanvien123", "employee", "Nhân viên mẫu"),
            ("cskh", "cskh123", "customer_service", "CSKH mẫu"),
            ("nhansu", "nhansu123", "hr", "Nhân sự mẫu"),
            ("admin", "admin123", "admin", "Quản trị"),
        ]:
            auth.save_user(uf, u, pw, role, name)
        print(f"Đã tạo 4 tài khoản demo trong {uf} (ĐỔI mật khẩu khi dùng thật)")
    print(f"Đã tạo dữ liệu mẫu trong {d}")


if __name__ == "__main__":
    main()

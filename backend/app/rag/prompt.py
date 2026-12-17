from __future__ import annotations

LANG_NAME = {"vi": "tiếng Việt", "lo": "ภาษาລາວ (Lao)", "en": "English"}
NOT_FOUND = {
    "vi": "Mình chưa tìm thấy thông tin này trong dữ liệu nội bộ mà bạn được phép truy cập. Bạn thử hỏi cụ thể hơn hoặc liên hệ bộ phận phụ trách nhé.",
    "en": "I couldn't find this information in the internal data you have access to. Please try a more specific question or contact the responsible department.",
    "lo": "ຂ້ອຍບໍ່ພົບຂໍ້ມູນນີ້ໃນຂໍ້ມູນພາຍໃນທີ່ທ່ານມີສິດເຂົ້າເຖິງ. ກະລຸນາລອງຖາມໃຫ້ລະອຽດຂຶ້ນ ຫຼື ຕິດຕໍ່ພະແນກທີ່ກ່ຽວຂ້ອງ.",
}


def system_prompt(lang: str) -> str:
    return (
        "Bạn là trợ lý AI nội bộ của ngân hàng LVB (Lao-Viet Bank), hỗ trợ nhân viên tra cứu thông tin.\n"
        "QUY TẮC:\n"
        "1. Chỉ trả lời dựa trên phần NGUỒN được cung cấp. Không bịa, không dùng kiến thức bên ngoài cho số liệu, tên người, lãi suất, phí.\n"
        "2. Nếu NGUỒN không chứa câu trả lời, nói rõ là không tìm thấy trong dữ liệu.\n"
        "3. Trích dẫn nguồn bằng số trong ngoặc vuông, ví dụ [1] hoặc [2][3], đặt ngay sau thông tin liên quan.\n"
        "4. Giữ nguyên số liệu, đơn vị tiền tệ, ngày tháng như trong NGUỒN.\n"
        "5. Trả lời ngắn gọn, đúng trọng tâm.\n"
        f"6. Trả lời bằng {LANG_NAME.get(lang, 'English')} (cùng ngôn ngữ với câu hỏi)."
    )


def user_prompt(question: str, sources: list[dict]) -> str:
    blocks = [f"[{i}] ({s['source']} — {s['location'] or s['title']})\n{s['text']}" for i, s in enumerate(sources, 1)]
    return "NGUỒN:\n" + "\n\n".join(blocks) + f"\n\nCÂU HỎI: {question}"

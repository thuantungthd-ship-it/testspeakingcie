import json
from typing import List, Tuple
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


class CambridgeScores(BaseModel):
    grammar_vocabulary: float = Field(description="Điểm Ngữ pháp & Từ vựng (thang 1.0 - 5.0)")
    pronunciation: float = Field(description="Điểm Phát âm & Ngữ điệu (thang 1.0 - 5.0)")
    discourse_management: float = Field(description="Điểm Độ trôi chảy & Mạch lạc (thang 1.0 - 5.0)")
    interactive_communication: float = Field(description="Điểm Phản xạ & Hiểu câu hỏi (thang 1.0 - 5.0)")


class CambridgeEvaluation(BaseModel):
    cambridge_level: str = Field(
        description="Cấp độ Cambridge đề xuất: Pre-Starters, Starters, Movers, KET (A2), PET (B1), hoặc FCE (B2)"
    )
    cefr_level: str = Field(description="Khung CEFR tương ứng: Pre-A1, A1, A2, B1, B2")
    overall_score: float = Field(description="Điểm trung bình tổng (thang 1.0 - 5.0)")
    scores: CambridgeScores
    transcript_summary: List[str] = Field(description="Tóm tắt ngắn những gì học viên đã nói ở từng câu")
    strengths: List[str] = Field(description="2-3 điểm mạnh nổi bật bằng tiếng Việt")
    areas_to_improve: List[str] = Field(description="2-3 điểm cần cải thiện cụ thể bằng tiếng Việt")
    consultant_note: str = Field(description="Lời khuyên ngắn bằng tiếng Việt cho tư vấn viên khi trao đổi với phụ huynh/học viên")


def evaluate_speaking(
    api_key: str,
    student_name: str,
    age_group_label: str,
    qa_pairs: List[Tuple[str, bytes, str]],
) -> dict:
    """
    Gửi danh sách (question_text, audio_bytes, mime_type) lên Gemini API
    để chấm điểm Speaking theo chuẩn Cambridge.
    """
    client = genai.Client(api_key=api_key)

    system_prompt = f"""
    Bạn là giám khảo chấm thi Speaking chuẩn Cambridge Assessment English.
    Hãy nghe kỹ các file âm thanh trả lời của học viên dưới đây và đánh giá xếp lớp đầu vào.

    Thông tin học viên:
    - Tên: {student_name}
    - Nhóm kiểm tra: {age_group_label}

    Hướng dẫn chấm điểm:
    1. Chấm khách quan theo 4 tiêu chí Cambridge (thang điểm từ 1.0 đến 5.0, làm tròn 0.5).
    2. Quy đổi cấp độ Cambridge hợp lý với độ tuổi và năng lực thực tế trong audio:
       - Pre-Starters / Starters (Pre-A1): chỉ nói được từ đơn, cụm từ ngắn, ngập ngừng nhiều.
       - Movers (A1): nói được câu đơn cơ bản, mô tả được ý đơn giản.
       - KET (A2): giao tiếp được chủ đề quen thuộc, dùng được thì quá khứ/tương lai cơ bản.
       - PET (B1): trình bày được lý do, quan điểm mạch lạc, dùng câu ghép và từ nối tốt.
       - FCE (B2): nói trôi chảy, tự nhiên, từ vựng phong phú, biết lập luận phản biện.
    3. Nếu file âm thanh im lặng hoặc học viên không trả lời được, hãy ghi nhận thẳng thắn và xếp về cấp độ cơ bản nhất của nhóm tuổi đó.
    4. Toàn bộ phần nhận xét (strengths, areas_to_improve, consultant_note) viết bằng tiếng Việt tự nhiên, lịch sự, mang tính khích lệ.
    """

    contents = [system_prompt]

    for idx, (q_text, audio_bytes, mime_type) in enumerate(qa_pairs, start=1):
        contents.append(f"\n--- Câu hỏi {idx}: {q_text} ---\nCâu trả lời bằng giọng nói của học viên:")
        if audio_bytes and len(audio_bytes) > 500:
            contents.append(
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
            )
        else:
            contents.append("(Học viên không có tín hiệu âm thanh ở câu này)")

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CambridgeEvaluation,
            temperature=0.2,
        ),
    )

    return json.loads(response.text)

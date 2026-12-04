import os
import json
import base64
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from gemini_service import evaluate_speaking

load_dotenv()

st.set_page_config(
    page_title="AI Speaking Placement Test - Cambridge",
    page_icon="🎙️",
    layout="wide",
)

# Custom CSS cho giao diện gọn đẹp
st.markdown(
    """
    <style>
    .teacher-card {
        border-radius: 16px;
        padding: 16px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        text-align: center;
    }
    .question-box {
        border-radius: 14px;
        padding: 20px;
        background: #eff6ff;
        border-left: 5px solid #2563eb;
        font-size: 1.15rem;
        font-weight: 500;
        color: #1e293b;
        margin-bottom: 16px;
    }
    .score-card {
        border-radius: 12px;
        padding: 16px;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_api_key() -> str:
    # Ưu tiên Streamlit Secrets -> biến môi trường -> ô nhập ở sidebar
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    if os.getenv("GEMINI_API_KEY"):
        return os.getenv("GEMINI_API_KEY")
    return st.session_state.get("manual_api_key", "")


@st.cache_data
def load_questions():
    with open("data/questions.json", "r", encoding="utf-8") as f:
        return json.load(f)


def render_tts_player(text: str, rate: float = 0.95, key_suffix: str = ""):
    """Tự động đọc câu hỏi bằng giọng tiếng Anh trình duyệt khi chưa có video .mp4."""
    safe_text = json.dumps(text)
    html_code = f"""
    <div style="display:flex; align-items:center; gap:10px; font-family:sans-serif;">
      <button id="replay-btn-{key_suffix}"
        style="padding:8px 14px; border-radius:8px; border:none; background:#2563eb; color:white; font-weight:600; cursor:pointer;">
        🔊 Nghe lại câu hỏi
      </button>
      <span id="tts-status-{key_suffix}" style="font-size:13px; color:#475569;">Giáo viên đang đọc câu hỏi...</span>
    </div>
    <script>
      (function() {{
        const text = {safe_text};
        const statusEl = document.getElementById("tts-status-{key_suffix}");
        function speak() {{
          if (!('speechSynthesis' in window)) {{
            statusEl.textContent = "Trình duyệt không hỗ trợ đọc tự động.";
            return;
          }}
          window.speechSynthesis.cancel();
          const utter = new SpeechSynthesisUtterance(text);
          utter.lang = "en-US";
          utter.rate = {rate};
          utter.onstart = () => {{ statusEl.textContent = "🎙️ Giáo viên đang nói..."; }};
          utter.onend = () => {{ statusEl.textContent = "✅ Đã hỏi xong — Mời học viên bấm Micro trả lời."; }};
          window.speechSynthesis.speak(utter);
        }}
        document.getElementById("replay-btn-{key_suffix}").addEventListener("click", speak);
        setTimeout(speak, 300);
      }})();
    </script>
    """
    components.html(html_code, height=52)


def build_printable_html(student_name: str, group_label: str, res: dict) -> str:
    scores = res["scores"]
    strengths_li = "".join(f"<li>{s}</li>" for s in res["strengths"])
    improve_li = "".join(f"<li>{s}</li>" for s in res["areas_to_improve"])
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Phiếu Kết Quả - {student_name}</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 30px auto; color: #1e293b; line-height: 1.6; }}
  .header {{ display: flex; justify-content: space-between; border-bottom: 2px solid #2563eb; padding-bottom: 12px; }}
  .badge {{ background: #eff6ff; border: 1px solid #bfdbfe; padding: 10px 18px; border-radius: 10px; text-align: right; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 20px 0; }}
  .card {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 12px; text-align: center; }}
  .box {{ border-radius: 10px; padding: 14px; margin-bottom: 14px; }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <h2 style="margin:0;">PHIẾU KẾT QUẢ KIỂM TRA NÓI ĐẦU VÀO</h2>
      <p style="margin:4px 0;">Học viên: <b>{student_name}</b> | {group_label}</p>
    </div>
    <div class="badge">
      <div style="font-size:12px; color:#2563eb;">CẤP ĐỘ ĐỀ XUẤT</div>
      <div style="font-size:22px; font-weight:bold; color:#1e3a8a;">{res['cambridge_level']}</div>
      <div style="font-size:12px;">CEFR: {res['cefr_level']} | Tổng: {res['overall_score']}/5.0</div>
    </div>
  </div>
  <div class="grid">
    <div class="card"><div>Ngữ pháp & Từ vựng</div><h3>{scores['grammar_vocabulary']}/5</h3></div>
    <div class="card"><div>Phát âm & Ngữ điệu</div><h3>{scores['pronunciation']}/5</h3></div>
    <div class="card"><div>Độ trôi chảy</div><h3>{scores['discourse_management']}/5</h3></div>
    <div class="card"><div>Phản xạ giao tiếp</div><h3>{scores['interactive_communication']}/5</h3></div>
  </div>
  <div class="box" style="background:#ecfdf5; border:1px solid #a7f3d0;">
    <h3 style="margin-top:0; color:#065f46;">Điểm mạnh nổi bật</h3>
    <ul>{strengths_li}</ul>
  </div>
  <div class="box" style="background:#fffbeb; border:1px solid #fde68a;">
    <h3 style="margin-top:0; color:#92400e;">Điểm cần cải thiện</h3>
    <ul>{improve_li}</ul>
  </div>
  <div class="box" style="background:#f8fafc; border:1px solid #e2e8f0;">
    <h3 style="margin-top:0;">Gợi ý dành cho tư vấn viên & phụ huynh</h3>
    <p>{res['consultant_note']}</p>
  </div>
</body>
</html>"""


# Khởi tạo Session State
if "stage" not in st.session_state:
    st.session_state.stage = "setup"  # setup | testing | result
if "q_index" not in st.session_state:
    st.session_state.q_index = 0
if "answers" not in st.session_state:
    st.session_state.answers = {}  # {q_id: (question_text, audio_bytes, mime_type)}
if "eval_result" not in st.session_state:
    st.session_state.eval_result = None

questions_db = load_questions()

# Sidebar cấu hình API Key nếu chưa có trong Secrets
with st.sidebar:
    st.header("⚙️ Cấu hình hệ thống")
    api_key = get_api_key()
    if api_key:
        st.success("Đã kết nối Gemini API Key")
    else:
        st.warning("Chưa tìm thấy GEMINI_API_KEY")
        manual_key = st.text_input("Nhập Gemini API Key để test:", type="password")
        if manual_key:
            st.session_state.manual_api_key = manual_key
            st.rerun()

    st.divider()
    st.caption("Hướng dẫn nhanh:")
    st.caption("1. Nhập tên & chọn nhóm tuổi.")
    st.caption("2. Nghe giáo viên AI hỏi & thu âm câu trả lời.")
    st.caption("3. Nhận phiếu điểm chuẩn Cambridge.")
    if st.button("🔄 Làm lại từ đầu", use_container_width=True):
        st.session_state.stage = "setup"
        st.session_state.q_index = 0
        st.session_state.answers = {}
        st.session_state.eval_result = None
        st.rerun()

# ==================== MÀN HÌNH 1: THIẾT LẬP ====================
if st.session_state.stage == "setup":
    st.title("🎙️ Kiểm Tra Kỹ Năng Nói Với Giáo Viên AI")
    st.caption("Đánh giá xếp lớp đầu vào theo chuẩn Cambridge (Starters, Movers, KET, PET, FCE)")

    col_left, col_right = st.columns([1, 2], gap="large")

    with col_left:
        if os.path.exists("data/images/teacher.jpg"):
            st.image("data/images/teacher.jpg", caption="Giáo viên AI đồng hành", use_container_width=True)
        else:
            st.info("Chưa có ảnh data/images/teacher.jpg")

    with col_right:
        student_name = st.text_input("Họ và tên học viên *", placeholder="Ví dụ: Nguyễn Minh Anh")
        group_keys = list(questions_db.keys())
        selected_key = st.radio(
            "Chọn nhóm độ tuổi / trình độ kiểm tra *",
            options=group_keys,
            format_func=lambda k: f"{questions_db[k]['label']} — {questions_db[k]['description']}",
        )

        st.write("")
        if st.button("🚀 Bắt đầu kiểm tra", type="primary", use_container_width=True):
            if not student_name.strip():
                st.error("Vui lòng nhập họ tên học viên.")
            elif not get_api_key():
                st.error("Vui lòng nhập Gemini API Key ở thanh bên trái (hoặc cấu hình trong Streamlit Secrets).")
            else:
                st.session_state.student_name = student_name.strip()
                st.session_state.group_key = selected_key
                st.session_state.q_index = 0
                st.session_state.answers = {}
                st.session_state.stage = "testing"
                st.rerun()

# ==================== MÀN HÌNH 2: PHÒNG THI ====================
elif st.session_state.stage == "testing":
    group = questions_db[st.session_state.group_key]
    q_list = group["questions"]
    idx = st.session_state.q_index
    q = q_list[idx]

    st.progress((idx + 1) / len(q_list), text=f"{group['label']} • Câu {idx + 1} / {len(q_list)}")

    col_avatar, col_content = st.columns([1, 1.3], gap="large")

    with col_avatar:
        video_path = q.get("video_path", "")
        if video_path and os.path.exists(video_path):
            st.video(video_path, autoplay=True)
        elif os.path.exists("data/images/teacher.jpg"):
            st.image("data/images/teacher.jpg", use_container_width=True)
        else:
            st.info("Giáo viên AI")

    with col_content:
        st.markdown(f'<div class="question-box">{q["text"]}</div>', unsafe_allow_html=True)

        # Nếu chưa có video .mp4 thì dùng giọng đọc tự động của trình duyệt
        if not (q.get("video_path") and os.path.exists(q["video_path"])):
            render_tts_player(q["text"], rate=group.get("speech_rate", 0.95), key_suffix=q["id"])

        img_path = q.get("image_path", "")
        if img_path and os.path.exists(img_path):
            st.image(img_path, caption="Tranh minh họa câu hỏi", width=360)

        st.markdown(f"**🎙️ Ghi âm câu trả lời (gợi ý tối đa {q['max_seconds']} giây):**")
        audio_value = st.audio_input(
            "Bấm biểu tượng Micro để nói, bấm lại để dừng:",
            key=f"audio_{q['id']}",
        )

        if audio_value is not None:
            audio_bytes = audio_value.getvalue()
            st.session_state.answers[q["id"]] = (q["text"], audio_bytes, "audio/wav")
            st.success("Đã ghi nhận câu trả lời của bạn!")

        st.write("")
        nav_col1, nav_col2 = st.columns(2)
        with nav_col1:
            if idx > 0 and st.button("⬅️ Câu trước", use_container_width=True):
                st.session_state.q_index -= 1
                st.rerun()

        with nav_col2:
            if idx < len(q_list) - 1:
                if st.button("Câu tiếp theo ➡️", type="primary", use_container_width=True):
                    if q["id"] not in st.session_state.answers:
                        st.session_state.answers[q["id"]] = (q["text"], b"", "audio/wav")
                    st.session_state.q_index += 1
                    st.rerun()
            else:
                if st.button("✅ Nộp bài & Chấm điểm AI", type="primary", use_container_width=True):
                    if q["id"] not in st.session_state.answers:
                        st.session_state.answers[q["id"]] = (q["text"], b"", "audio/wav")

                    qa_pairs = [
                        st.session_state.answers.get(item["id"], (item["text"], b"", "audio/wav"))
                        for item in q_list
                    ]
                    with st.spinner("Giáo viên AI đang nghe lại bài nói và chấm điểm chuẩn Cambridge..."):
                        try:
                            res = evaluate_speaking(
                                api_key=get_api_key(),
                                student_name=st.session_state.student_name,
                                age_group_label=group["label"],
                                qa_pairs=qa_pairs,
                            )
                            st.session_state.eval_result = res
                            st.session_state.stage = "result"
                            st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi khi gọi Gemini API: {e}")

# ==================== MÀN HÌNH 3: KẾT QUẢ ====================
elif st.session_state.stage == "result":
    res = st.session_state.eval_result
    group = questions_db[st.session_state.group_key]
    scores = res["scores"]

    st.title("📋 Phiếu Kết Quả Kiểm Tra Nói Đầu Vào")
    top_l, top_r = st.columns([2, 1])
    with top_l:
        st.subheader(f"Học viên: {st.session_state.student_name}")
        st.caption(f"Nhóm kiểm tra: {group['label']}")
    with top_r:
        st.metric(
            label="Cấp độ Cambridge đề xuất",
            value=res["cambridge_level"],
            delta=f"CEFR: {res['cefr_level']} • {res['overall_score']}/5.0",
        )

    st.divider()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ngữ pháp & Từ vựng", f"{scores['grammar_vocabulary']}/5.0")
    c2.metric("Phát âm & Ngữ điệu", f"{scores['pronunciation']}/5.0")
    c3.metric("Độ trôi chảy", f"{scores['discourse_management']}/5.0")
    c4.metric("Phản xạ giao tiếp", f"{scores['interactive_communication']}/5.0")

    st.write("")
    col_s, col_i = st.columns(2, gap="medium")
    with col_s:
        st.success("**Điểm mạnh nổi bật**")
        for item in res["strengths"]:
            st.markdown(f"- {item}")

    with col_i:
        st.warning("**Điểm cần cải thiện**")
        for item in res["areas_to_improve"]:
            st.markdown(f"- {item}")

    st.info(f"**Gợi ý cho tư vấn viên & phụ huynh:** {res['consultant_note']}")

    with st.expander("Xem tóm tắt nội dung học viên đã nói"):
        for idx, line in enumerate(res.get("transcript_summary", []), start=1):
            st.markdown(f"**Câu {idx}:** {line}")

    html_report = build_printable_html(st.session_state.student_name, group["label"], res)
    dl_col, reset_col = st.columns(2)
    with dl_col:
        st.download_button(
            label="📄 Tải phiếu kết quả (HTML / In PDF)",
            data=html_report,
            file_name=f"ket_qua_{st.session_state.student_name.replace(' ', '_')}.html",
            mime="text/html",
            use_container_width=True,
        )
    with reset_col:
        if st.button("🔄 Kiểm tra học viên mới", type="primary", use_container_width=True):
            st.session_state.stage = "setup"
            st.session_state.q_index = 0
            st.session_state.answers = {}
            st.session_state.eval_result = None
            st.rerun()

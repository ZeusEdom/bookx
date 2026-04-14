from __future__ import annotations

import streamlit as st

from src.config import get_settings
from src.guardrails import sanitize_user_text, validate_input
from src.ingestion import extract_text_from_upload
from src.qa import answer_question
from src.summarizer import summarize_book


st.set_page_config(page_title="Book Summary Bot", page_icon="book", layout="wide")

settings = get_settings()

st.markdown(
    """
<style>
    .stApp {
        background: linear-gradient(180deg, #f4f7fb 0%, #eef3f9 100%);
    }
    .khung-chinh {
        background: #ffffff;
        border: 1px solid #dce5f2;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(35, 63, 110, 0.06);
    }
    .tieu-de-nho {
        font-size: 15px;
        font-weight: 700;
        color: #1f3a5f;
        margin-bottom: 6px;
    }
    .mo-ta-nho {
        color: #4b5f7a;
        font-size: 14px;
        margin: 0;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.title("Trợ lý tóm tắt sách GenAI")
st.caption("Dán nội dung hoặc tải tệp lên để tạo bản tóm tắt và hỏi đáp theo ngữ cảnh.")


def hien_thi_loi_mo_hinh(exc: Exception) -> None:
    exc_text = str(exc)
    if "invalid_api_key" in exc_text or "Incorrect API key" in exc_text:
        st.error(
            "API key không hợp lệ. Hãy thay GENAI_API_KEY bằng key đúng trong .env, "
            "sau đó khởi động lại Streamlit."
        )
    elif "RateLimitError" in exc_text or "RESOURCE_EXHAUSTED" in exc_text or "quota" in exc_text.lower():
        st.error(
            "Bạn đã vượt quota free-tier của Gemini (429). Hãy chờ quota reset hoặc bật billing, "
            "sau đó thử lại."
        )
    else:
        st.error(f"Có lỗi khi gọi mô hình: {exc}")

with st.sidebar:
    st.header("Cấu hình")
    st.write(f"Mô hình: {settings.model}")

    ngon_ngu_hien_thi = {
        "Vietnamese": "Tiếng Việt",
        "English": "Tiếng Anh",
        "Japanese": "Tiếng Nhật",
    }
    ma_ngon_ngu = [settings.default_output_language, "Vietnamese", "English", "Japanese"]
    ma_ngon_ngu = list(dict.fromkeys(ma_ngon_ngu))
    output_language = st.selectbox(
        "Ngôn ngữ đầu ra",
        ma_ngon_ngu,
        index=0,
        format_func=lambda x: ngon_ngu_hien_thi.get(x, x),
    )

    phong_cach_map = {
        "Neutral": "Trung tính",
        "Academic": "Học thuật",
        "Storytelling": "Kể chuyện",
        "Executive": "Điều hành",
    }
    style = st.selectbox(
        "Phong cách",
        list(phong_cach_map.keys()),
        index=0,
        format_func=lambda x: phong_cach_map[x],
    )

    do_dai_map = {"Short": "Ngắn", "Medium": "Vừa", "Long": "Dài"}
    length = st.selectbox(
        "Độ dài",
        list(do_dai_map.keys()),
        index=1,
        format_func=lambda x: do_dai_map[x],
    )

    st.markdown("---")
    st.markdown("**Mẹo sử dụng nhanh**")
    st.markdown("- Dùng nội dung từ 1 đến 3 chương để tóm tắt rõ hơn.")
    st.markdown("- Nếu văn bản dài, hệ thống tự chia đoạn để xử lý ổn định.")
    st.markdown("- Tab Hỏi đáp chỉ trả lời dựa trên nội dung bạn đã cung cấp.")

if "source_text" not in st.session_state:
    st.session_state.source_text = ""

st.subheader("Nguon du lieu")
uploaded_file = st.file_uploader(
    "Tải tệp TXT/PDF (hoặc dán nội dung bên dưới)",
    type=["txt", "pdf"],
)

if uploaded_file is not None:
    try:
        extracted = extract_text_from_upload(uploaded_file.name, uploaded_file.getvalue())
        st.session_state.source_text = extracted
        st.success(f"Đã tải và trích xuất nội dung từ {uploaded_file.name}")
    except Exception as exc:
        st.error(f"Không đọc được tệp: {exc}")

st.session_state.source_text = st.text_area(
    "Nội dung sách",
    value=st.session_state.source_text,
    placeholder="Dán nội dung chương sách hoặc tải tệp TXT/PDF...",
    height=320,
)

summary_tab, qa_tab = st.tabs(["Tóm tắt", "Hỏi đáp"])

with summary_tab:
    left, right = st.columns([2, 1])
    with right:
        st.markdown('<div class="khung-chinh">', unsafe_allow_html=True)
        st.markdown('<div class="tieu-de-nho">Gợi ý nhập liệu</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="mo-ta-nho">Dùng nội dung đủ dài và có ngữ cảnh rõ để kết quả tóm tắt tốt hơn.</p>',
            unsafe_allow_html=True,
        )
        st.markdown("- Ưu tiên 1 đến 3 chương liên tiếp.")
        st.markdown("- Có thể đổi phong cách để so sánh kết quả.")
        st.markdown("- Kết quả gồm TL;DR, ý chính và điểm rút ra.")
        st.markdown("</div>", unsafe_allow_html=True)

    with left:
        if st.button("Tóm tắt sách", type="primary", use_container_width=True):
            cleaned = sanitize_user_text(st.session_state.source_text, settings.max_input_chars)
            is_valid, error_message = validate_input(cleaned)

            if not settings.api_key:
                st.error("Bạn chưa cấu hình GENAI_API_KEY trong .env hoặc Streamlit secrets")
            elif not is_valid:
                st.warning(error_message)
            else:
                with st.spinner("Đang phân tích và tóm tắt..."):
                    try:
                        summary = summarize_book(
                            text=cleaned,
                            settings=settings,
                            output_language=output_language,
                            style=style,
                            length=length,
                        )
                        st.success("Hoàn tất")
                        st.markdown("### Kết quả")
                        st.markdown(summary)
                    except Exception as exc:
                        hien_thi_loi_mo_hinh(exc)

with qa_tab:
    st.subheader("Hỏi đáp theo nội dung sách")
    question = st.text_input("Nhập câu hỏi", placeholder="Nhân vật chính học được bài học gì?")

    if st.button("Trả lời", use_container_width=True):
        cleaned = sanitize_user_text(st.session_state.source_text, settings.max_input_chars)
        is_valid, error_message = validate_input(cleaned)

        if not settings.api_key:
            st.error("Bạn chưa cấu hình GENAI_API_KEY trong .env hoặc Streamlit secrets")
        elif not is_valid:
            st.warning(error_message)
        elif not question.strip():
            st.warning("Hãy nhập câu hỏi trước khi trả lời")
        else:
            with st.spinner("Đang tìm ngữ cảnh và trả lời..."):
                try:
                    answer = answer_question(
                        source_text=cleaned,
                        question=question.strip(),
                        settings=settings,
                        output_language=output_language,
                    )
                    st.markdown("### Trả lời")
                    st.markdown(answer)
                except Exception as exc:
                    hien_thi_loi_mo_hinh(exc)

st.divider()
st.markdown(
    """
### Giá trị portfolio
- Prompt engineering + guardrails.
- Multi-step summarization (map-reduce) cho văn bản dài.
- Tải TXT/PDF và hỏi đáp có grounding theo ngữ cảnh.
- Giao diện sáng, dễ nhìn, phù hợp demo với người dùng phổ thông.
"""
)

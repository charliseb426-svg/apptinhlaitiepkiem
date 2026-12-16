
import os
import streamlit as st
from google import genai
from google.genai import types


# ==========================================
# 1. CẤU HÌNH TRANG
# ==========================================

st.set_page_config(
    page_title="Tính lãi đơn và lãi kép",
    page_icon="💰",
    layout="centered"
)

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==========================================
# 2. CẤU HÌNH GEMINI API
# ==========================================

def get_secret(name):
    """Lấy giá trị từ Streamlit Secrets hoặc biến môi trường."""

    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def get_api_key():
    return get_secret("GOOGLE_API_KEY")


def get_ai_client():
    api_key = get_api_key()

    if not api_key:
        return None

    return genai.Client(api_key=api_key)


# Khởi tạo Gemini client
@st.cache_resource
def load_ai_client(api_key):
    return genai.Client(api_key=api_key)


# ==========================================
# 3. HƯỚNG DẪN CHO CHATBOT
# ==========================================

SYSTEM_PROMPT = """
Bạn là một trợ lý AI chuyên về Tài chính và Toán tài chính.

Nhiệm vụ của bạn:
1. Giải thích lãi đơn và lãi kép.
2. Hướng dẫn sử dụng công thức tính giá trị tương lai.
3. Giải thích các biến C, i, n và FV.
4. Hướng dẫn giải các bài tập về lãi suất.
5. Phân biệt lãi suất đơn và lãi suất kép.
6. Giải thích kết quả tính toán của ứng dụng.

Công thức lãi đơn:
FV = C * (1 + i * n)

Công thức lãi kép:
FV = C * (1 + i) ** n

Trong đó:
- C: Vốn ban đầu.
- i: Lãi suất mỗi kỳ ở dạng số thập phân.
- n: Số kỳ.
- FV: Giá trị tương lai.

Yêu cầu trả lời:
- Sử dụng tiếng Việt.
- Giải thích dễ hiểu, rõ ràng.
- Có ví dụ minh họa khi cần thiết.
- Trình bày công thức khi giải bài tập.
- Không tự ý thay đổi dữ liệu người dùng nhập.
- Nếu câu hỏi không liên quan đến tài chính,
  hãy trả lời ngắn gọn và hướng người dùng về
  chủ đề tài chính.
"""


# ==========================================
# 4. TIÊU ĐỀ ỨNG DỤNG
# ==========================================

st.title("💰 CÔNG CỤ TÍNH LÃI ĐƠN VÀ LÃI KÉP")

st.write(
    "Chương trình tính giá trị tương lai dựa trên "
    "vốn ban đầu, lãi suất và số kỳ."
)

st.divider()


# ==========================================
# 5. NHẬP DỮ LIỆU
# ==========================================

st.subheader("1. Nhập thông tin")

c = st.number_input(
    "Vốn ban đầu (C):",
    min_value=0.0,
    value=100.0,
    step=10.0
)

i = st.number_input(
    "Lãi suất mỗi kỳ (%):",
    min_value=0.0,
    value=1.0,
    step=0.5
)

n = st.number_input(
    "Số kỳ (n):",
    min_value=1,
    value=3,
    step=1
)

# Chuyển lãi suất phần trăm thành số thập phân
interest_rate = i / 100


# ==========================================
# 6. TÍNH TOÁN
# ==========================================

if st.button("TÍNH KẾT QUẢ", type="primary"):

    # Tính lãi đơn
    simple_interest = c * (1 + interest_rate * n)

    # Tính lãi kép
    compound_interest = c * (1 + interest_rate) ** n

    # Lưu kết quả vào session state
    st.session_state["calculation"] = {
        "C": c,
        "i": i,
        "n": n,
        "simple": simple_interest,
        "compound": compound_interest
    }


# ==========================================
# 7. HIỂN THỊ KẾT QUẢ
# ==========================================

if "calculation" in st.session_state:

    result = st.session_state["calculation"]

    st.divider()
    st.subheader("2. Kết quả tính toán")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="Giá trị tương lai (Lãi đơn)",
            value=f"{result['simple']:,.2f}"
        )

    with col2:
        st.metric(
            label="Giá trị tương lai (Lãi kép)",
            value=f"{result['compound']:,.2f}"
        )

    st.divider()

    # So sánh kết quả
    difference = result["compound"] - result["simple"]

    st.subheader("3. So sánh")

    st.write(f"**Chênh lệch:** {difference:,.4f}")

    if result["compound"] > result["simple"]:
        st.success("Lãi kép có giá trị lớn hơn lãi đơn.")

    elif result["compound"] == result["simple"]:
        st.info("Lãi đơn và lãi kép có giá trị bằng nhau.")

    else:
        st.info("Lãi kép có giá trị nhỏ hơn lãi đơn.")

    # Hiển thị công thức
    st.subheader("4. Công thức")

    st.latex(r"FV_{\text{đơn}} = C(1+in)")

    st.latex(r"FV_{\text{kép}} = C(1+i)^n")


# ==========================================
# 8. CHATBOT GEMINI AI
# ==========================================

st.divider()

st.title("🤖 CHATBOT AI GEMINI")

st.write(
    "Trợ lý AI hỗ trợ giải đáp các câu hỏi về "
    "lãi đơn, lãi kép và kiến thức tài chính."
)

st.caption(f"Model đang sử dụng: {GEMINI_MODEL}")

# Kiểm tra API KEY
api_key = get_api_key()

if not api_key:

    st.warning(
        "Chưa tìm thấy GOOGLE_API_KEY. "
        "Vui lòng cấu hình API KEY để sử dụng chatbot."
    )

else:

    # Khởi tạo client
    try:
        client = load_ai_client(api_key)

        st.success("Gemini AI đã sẵn sàng!")

        # Khởi tạo lịch sử trò chuyện
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Nút xóa lịch sử
        if st.button("🗑️ Xóa lịch sử trò chuyện"):
            st.session_state.chat_history = []
            st.rerun()

        # Hiển thị lịch sử trò chuyện
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Nhập câu hỏi
        user_question = st.chat_input(
            "Nhập câu hỏi của bạn về lãi đơn, lãi kép..."
        )

        if user_question:

            # Hiển thị câu hỏi
            with st.chat_message("user"):
                st.markdown(user_question)

            # Lưu dữ liệu tính toán hiện tại làm ngữ cảnh
            calculation = st.session_state.get(
                "calculation",
                None
            )

            if calculation:

                calculation_context = f"""
                Dữ liệu tính toán hiện tại:
                - Vốn ban đầu: {calculation['C']}
                - Lãi suất mỗi kỳ: {calculation['i']}%
                - Số kỳ: {calculation['n']}
                - Kết quả lãi đơn: {calculation['simple']:.4f}
                - Kết quả lãi kép: {calculation['compound']:.4f}
                """

            else:

                calculation_context = (
                    "Người dùng chưa thực hiện phép tính nào."
                )

            # Tạo nội dung hội thoại
            contents = []

            # Lấy 12 tin nhắn gần nhất để giữ ngữ cảnh
            for message in st.session_state.chat_history[-12:]:

                contents.append({
                    "role": message["role"],
                    "parts": [
                        {"text": message["content"]}
                    ]
                })

            # Thêm câu hỏi hiện tại
            contents.append({
                "role": "user",
                "parts": [
                    {
                        "text": (
                            f"{calculation_context}\n\n"
                            f"Câu hỏi của người dùng: {user_question}"
                        )
                    }
                ]
            })

            # Gửi câu hỏi đến Gemini
            with st.chat_message("assistant"):

                with st.spinner("Gemini đang suy nghĩ..."):

                    try:

                        response = client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=contents,
                            config=types.GenerateContentConfig(
                                system_instruction=SYSTEM_PROMPT
                            )
                        )

                        answer = response.text

                        if not answer:
                            answer = "Gemini chưa tạo được câu trả lời. Vui lòng thử lại."

                        st.markdown(answer)

                        # Lưu lịch sử trò chuyện
                        st.session_state.chat_history.append({
                            "role": "user",
                            "content": user_question
                        })

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(
                            f"Không thể kết nối Gemini API: {str(e)}"
                        )

    except Exception as e:

        st.error(f"Lỗi khởi tạo Gemini: {str(e)}")


# ==========================================
# 9. THÔNG TIN CUỐI TRANG
# ==========================================

st.divider()

st.caption(
    "Ứng dụng tính lãi đơn, lãi kép và hỗ trợ "
    "học tập bằng Gemini AI."
)

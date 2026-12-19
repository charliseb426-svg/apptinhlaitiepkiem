
import os
import streamlit as st
from google import genai
from google.genai import types
from supabase import create_client


# ==========================================
# 1. CAU HINH TRANG
# ==========================================

st.set_page_config(
    page_title="Tinh lai don va lai kep",
    page_icon="💰",
    layout="centered"
)

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==========================================
# 2. DOC STREAMLIT SECRETS
# ==========================================

def get_secret(name):
    """Lay thong tin tu Streamlit Secrets hoac bien moi truong."""

    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def get_api_key():
    return get_secret("GOOGLE_API_KEY")


def get_supabase_url():
    return get_secret("SUPABASE_URL")


def get_supabase_key():
    return get_secret("SUPABASE_KEY")


# ==========================================
# 3. KET NOI SUPABASE
# ==========================================

@st.cache_resource
def load_supabase(url, key):
    """Khoi tao ket noi Supabase."""

    return create_client(url, key)


def connect_supabase():

    url = get_supabase_url()
    key = get_supabase_key()

    if not url or not key:
        raise ValueError(
            "Chua cau hinh SUPABASE_URL hoac SUPABASE_KEY."
        )

    return load_supabase(url, key)


# ==========================================
# 4. KET NOI GEMINI AI
# ==========================================

@st.cache_resource
def load_ai_client(api_key):
    return genai.Client(api_key=api_key)


def get_ai_client():

    api_key = get_api_key()

    if not api_key:
        return None

    return load_ai_client(api_key)


# ==========================================
# 5. HUONG DAN CHO CHATBOT
# ==========================================

SYSTEM_PROMPT = """
Ban la mot tro ly AI chuyen ve Tai chinh va Toan tai chinh.

Nhiem vu cua ban:
1. Giai thich lai don va lai kep.
2. Huong dan su dung cong thuc tinh gia tri tuong lai.
3. Giai thich cac bien C, i, n va FV.
4. Huong dan giai cac bai tap ve lai suat.
5. Phan biet lai suat don va lai suat kep.
6. Giai thich ket qua tinh toan cua ung dung.

Cong thuc lai don:
FV = C * (1 + i * n)

Cong thuc lai kep:
FV = C * (1 + i) ** n

Trong do:
- C: Von ban dau.
- i: Lai suat moi ky o dang so thap phan.
- n: So ky.
- FV: Gia tri tuong lai.

Yeu cau tra loi:
- Su dung tieng Viet.
- Giai thich de hieu, ro rang.
- Co vi du minh hoa khi can thiet.
- Trinh bay cong thuc khi giai bai tap.
- Khong tu y thay doi du lieu nguoi dung nhap.
- Neu cau hoi khong lien quan den tai chinh,
  hay tra loi ngan gon va huong nguoi dung ve
  chu de tai chinh.
"""


# ==========================================
# 6. QUAN LY PHIEN TRO CHUYEN
# ==========================================

def create_chat_session(supabase):

    response = supabase.table(
        "chat_sessions"
    ).insert({
        "title": "Tro chuyen ve tai chinh"
    }).execute()

    return response.data[0]["id"]


def load_chat_history(supabase, session_id):

    response = supabase.table(
        "chat_messages"
    ).select("*").eq(
        "session_id", session_id
    ).order(
        "created_at", desc=False
    ).execute()

    return [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in response.data
    ]


def save_chat_message(
    supabase,
    session_id,
    role,
    content
):

    supabase.table(
        "chat_messages"
    ).insert({
        "session_id": session_id,
        "role": role,
        "content": content
    }).execute()


def delete_chat_history(supabase, session_id):

    supabase.table(
        "chat_messages"
    ).delete().eq(
        "session_id", session_id
    ).execute()


# ==========================================
# 7. LUU KET QUA TINH TOAN
# ==========================================

def save_calculation(
    supabase,
    c,
    i,
    n,
    simple_interest,
    compound_interest
):

    data = {
        "initial_capital": c,
        "interest_rate": i,
        "periods": n,
        "simple_interest": simple_interest,
        "compound_interest": compound_interest
    }

    response = supabase.table(
        "calculations"
    ).insert(data).execute()

    return response.data


# ==========================================
# 8. TIEU DE UNG DUNG
# ==========================================

st.title("💰 CÔNG CỤ TÍNH LÃI ĐƠN VÀ LÃI KÉP")

st.write(
    "Chương trình tính giá trị tương lai dựa trên "
    "vốn ban đầu, lãi suất và số kỳ."
)

st.divider()


# ==========================================
# 9. KET NOI DATABASE
# ==========================================

supabase = None

try:

    supabase = connect_supabase()

    st.success("Đã kết nối Supabase thành công!")

    # Tao phien chat neu chua co
    if "supabase_session_id" not in st.session_state:

        session_id = create_chat_session(supabase)

        st.session_state.supabase_session_id = session_id

        st.session_state.chat_history = load_chat_history(
            supabase,
            session_id
        )

except Exception as e:

    st.error(f"Lỗi kết nối Supabase: {str(e)}")


# ==========================================
# 10. NHAP DU LIEU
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

interest_rate = i / 100


# ==========================================
# 11. TINH TOAN VA LUU SUPABASE
# ==========================================

if st.button("TÍNH KẾT QUẢ", type="primary"):

    # Tinh lai don
    simple_interest = c * (
        1 + interest_rate * n
    )

    # Tinh lai kep
    compound_interest = c * (
        1 + interest_rate
    ) ** n

    # Luu vao session state
    st.session_state["calculation"] = {
        "C": c,
        "i": i,
        "n": n,
        "simple": simple_interest,
        "compound": compound_interest
    }

    # Luu vao Supabase
    if supabase is not None:

        try:

            save_calculation(
                supabase,
                c,
                i,
                n,
                simple_interest,
                compound_interest
            )

            st.success(
                "Đã lưu kết quả tính toán vào Supabase!"
            )

        except Exception as e:

            st.error(
                f"Không thể lưu kết quả: {str(e)}"
            )

    else:

        st.warning(
            "Chưa kết nối Supabase. "
            "Kết quả chỉ được lưu trong phiên Streamlit hiện tại."
        )


# ==========================================
# 12. HIEN THI KET QUA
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

    difference = (
        result["compound"] - result["simple"]
    )

    st.subheader("3. So sánh")

    st.write(
        f"**Chênh lệch:** {difference:,.4f}"
    )

    if result["compound"] > result["simple"]:

        st.success(
            "Lãi kép có giá trị lớn hơn lãi đơn."
        )

    elif result["compound"] == result["simple"]:

        st.info(
            "Lãi đơn và lãi kép có giá trị bằng nhau."
        )

    else:

        st.info(
            "Lãi kép có giá trị nhỏ hơn lãi đơn."
        )

    st.subheader("4. Công thức")

    st.latex(r"FV_{\text{đơn}} = C(1+in)")

    st.latex(r"FV_{\text{kép}} = C(1+i)^n")


# ==========================================
# 13. CHATBOT GEMINI AI
# ==========================================

st.divider()

st.title("🤖 CHATBOT AI GEMINI")

st.write(
    "Trợ lý AI hỗ trợ giải đáp các câu hỏi về "
    "lãi đơn, lãi kép và kiến thức tài chính."
)

st.caption(
    f"Model đang sử dụng: {GEMINI_MODEL}"
)

api_key = get_api_key()

if not api_key:

    st.warning(
        "Chưa tìm thấy GOOGLE_API_KEY. "
        "Vui lòng cấu hình API KEY để sử dụng chatbot."
    )

else:

    try:

        client = get_ai_client()

        st.success("Gemini AI đã sẵn sàng!")

        # Khoi tao lich su neu chua co
        if "chat_history" not in st.session_state:

            if (
                supabase is not None
                and "supabase_session_id" in st.session_state
            ):

                st.session_state.chat_history = load_chat_history(
                    supabase,
                    st.session_state.supabase_session_id
                )

            else:

                st.session_state.chat_history = []

        # Nut xoa lich su
        if st.button("🗑️ Xóa lịch sử trò chuyện"):

            if (
                supabase is not None
                and "supabase_session_id" in st.session_state
            ):

                try:

                    delete_chat_history(
                        supabase,
                        st.session_state.supabase_session_id
                    )

                    st.session_state.chat_history = []

                    st.success(
                        "Đã xóa lịch sử trò chuyện trên Supabase!"
                    )

                except Exception as e:

                    st.error(
                        f"Lỗi khi xóa lịch sử: {str(e)}"
                    )

            else:

                st.session_state.chat_history = []

            st.rerun()

        # Hien thi lich su
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # Nhap cau hoi
        user_question = st.chat_input(
            "Nhập câu hỏi của bạn về lãi đơn, lãi kép..."
        )

        if user_question:

            # Hien thi cau hoi
            with st.chat_message("user"):

                st.markdown(user_question)

            # Lay du lieu tinh toan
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

            # Tao noi dung hoi thoai
            contents = []

            # Lay 12 tin nhan gan nhat
            for message in st.session_state.chat_history[-12:]:

                contents.append({
                    "role": (
                        "model"
                        if message["role"] == "assistant"
                        else "user"
                    ),
                    "parts": [
                        {"text": message["content"]}
                    ]
                })

            # Them cau hoi hien tai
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

            # Gui cau hoi den Gemini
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

                            answer = (
                                "Gemini chưa tạo được câu trả lời. "
                                "Vui lòng thử lại."
                            )

                        st.markdown(answer)

                        # Luu lich su vao session state
                        st.session_state.chat_history.append({
                            "role": "user",
                            "content": user_question
                        })

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                        # Luu cau hoi va cau tra loi vao Supabase
                        if (
                            supabase is not None
                            and "supabase_session_id" in st.session_state
                        ):

                            try:

                                session_id = (
                                    st.session_state.supabase_session_id
                                )

                                save_chat_message(
                                    supabase,
                                    session_id,
                                    "user",
                                    user_question
                                )

                                save_chat_message(
                                    supabase,
                                    session_id,
                                    "assistant",
                                    answer
                                )

                            except Exception as db_error:

                                st.error(
                                    "Gemini đã trả lời nhưng không thể "
                                    f"lưu lịch sử vào Supabase: {db_error}"
                                )

                    except Exception as e:

                        st.error(
                            f"Không thể kết nối Gemini API: {str(e)}"
                        )

    except Exception as e:

        st.error(
            f"Lỗi khởi tạo Gemini: {str(e)}"
        )


# ==========================================
# 14. THONG TIN CUOI TRANG
# ==========================================

st.divider()

st.caption(
    "Ứng dụng tính lãi đơn, lãi kép và hỗ trợ "
    "học tập bằng Gemini AI."
)

st.caption(
    "Database: Supabase | AI: Google Gemini"
)

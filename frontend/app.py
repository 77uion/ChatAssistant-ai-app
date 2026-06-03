"""
Streamlit 前端 - AI 对话聊天界面
调用 FastAPI 后端接口实现可视化对话。

启动命令: streamlit run frontend/app.py
"""

import streamlit as st
import requests
from datetime import datetime

# ==================== 配置 ====================
# 后端 API 地址（请根据实际部署修改）
API_BASE_URL = "http://127.0.0.1:8000"

# 页面配置
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== 自定义样式 ====================
st.markdown("""
<style>
    /* 主标题 */
    .main-title {
        font-size: 28px;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 5px;
    }
    .sub-title {
        font-size: 14px;
        color: #888;
        margin-bottom: 20px;
    }
    /* 聊天消息气泡 */
    .user-msg {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 8px 0;
        max-width: 80%%;
        margin-left: auto;
        word-wrap: break-word;
    }
    .assistant-msg {
        background: #f0f2f6;
        color: #1a1a2e;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 8px 0;
        max-width: 80%%;
        word-wrap: break-word;
    }
    /* 侧边栏 */
    .session-item {
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 8px;
        cursor: pointer;
        transition: background 0.2s;
    }
    .session-item:hover {
        background: #e8e8e8;
    }
    .session-item.active {
        background: #d0e4ff;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ==================== 会话状态初始化 ====================
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "sessions" not in st.session_state:
    st.session_state.sessions = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "need_refresh" not in st.session_state:
    st.session_state.need_refresh = True


# ==================== API 调用函数 ====================

def api_create_session() -> int | None:
    """创建新会话"""
    try:
        resp = requests.post(
            f"{API_BASE_URL}/api/sessions/create",
            json={"user_id": 1, "title": "新对话"},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["id"]
    except Exception as e:
        st.error(f"创建会话失败: {e}")
    return None


def api_list_sessions() -> list:
    """获取会话列表"""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/api/sessions/list",
            params={"user_id": 1},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("sessions", [])
    except Exception as e:
        st.error(f"获取会话列表失败: {e}")
    return []


def api_delete_session(session_id: int) -> bool:
    """删除会话"""
    try:
        resp = requests.delete(
            f"{API_BASE_URL}/api/sessions/delete/{session_id}",
            timeout=10,
        )
        return resp.status_code == 200
    except Exception as e:
        st.error(f"删除会话失败: {e}")
    return False


def api_get_messages(session_id: int) -> list:
    """获取会话消息"""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/api/chat/messages/{session_id}",
            timeout=10,
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        st.error(f"获取消息失败: {e}")
    return []


def api_send_message(session_id: int, message: str) -> str | None:
    """发送消息并获取AI回复"""
    try:
        resp = requests.post(
            f"{API_BASE_URL}/api/chat/send",
            json={"session_id": session_id, "message": message},
            timeout=120,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["reply"]
        else:
            detail = resp.json().get("detail", "未知错误")
            st.error(f"发送失败: {detail}")
    except requests.exceptions.Timeout:
        st.error("请求超时，API 响应时间过长，请重试。")
    except Exception as e:
        st.error(f"请求异常: {e}")
    return None


def refresh_sessions():
    """刷新会话列表"""
    st.session_state.sessions = api_list_sessions()
    st.session_state.need_refresh = False


def load_messages():
    """加载当前会话的消息"""
    if st.session_state.current_session_id:
        st.session_state.messages = api_get_messages(
            st.session_state.current_session_id
        )
    else:
        st.session_state.messages = []


# ==================== 侧边栏：会话管理 ====================
with st.sidebar:
    st.markdown("## 🤖 AI Chat Assistant")
    st.markdown("---")

    # 刷新会话列表
    if st.session_state.need_refresh:
        refresh_sessions()

    # 新建会话按钮
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.button("➕ 新建对话", use_container_width=True, type="primary"):
            new_id = api_create_session()
            if new_id:
                st.session_state.current_session_id = new_id
                st.session_state.messages = []
                st.session_state.need_refresh = True
                st.rerun()

    with col2:
        if st.button("🔄", use_container_width=True, help="刷新列表"):
            st.session_state.need_refresh = True
            st.rerun()

    st.markdown("### 📋 对话列表")

    # 显示会话列表
    sessions = st.session_state.sessions
    if not sessions:
        st.info("暂无对话，点击上方按钮新建。")
    else:
        for s in sessions:
            session_id = s["id"]
            is_active = session_id == st.session_state.current_session_id

            # 显示会话条目
            col_title, col_del = st.columns([4, 1])
            with col_title:
                button_style = "primary" if is_active else "secondary"
                if st.button(
                    s.get("title", "新对话")[:20],
                    key=f"session_{session_id}",
                    use_container_width=True,
                    type=button_style,
                ):
                    st.session_state.current_session_id = session_id
                    st.rerun()
            with col_del:
                if st.button("🗑️", key=f"del_{session_id}", help=f"删除对话"):
                    if api_delete_session(session_id):
                        if st.session_state.current_session_id == session_id:
                            st.session_state.current_session_id = None
                            st.session_state.messages = []
                        st.session_state.need_refresh = True
                        st.rerun()

    st.markdown("---")
    st.caption("Powered by DeepSeek + FastAPI + Streamlit")
    st.caption(f"后端地址: {API_BASE_URL}")


# ==================== 主区域：聊天界面 ====================
st.markdown('<p class="main-title">🤖 AI 对话小助手</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">基于 DeepSeek 大模型 · 支持多轮对话上下文</p>', unsafe_allow_html=True)

# 加载当前会话消息
if st.session_state.current_session_id:
    load_messages()

# 显示聊天消息
chat_container = st.container()
with chat_container:
    if not st.session_state.current_session_id:
        # 无会话提示
        st.info("👈 请在左侧选择或创建一个对话会话开始聊天")
    elif not st.session_state.messages:
        # 空会话提示
        st.info("💬 开始你的第一条消息吧！")
    else:
        for msg in st.session_state.messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            time_str = msg.get("created_at", "")[:19].replace("T", " ")

            if role == "user":
                st.markdown(
                    f'<div class="user-msg"><b>👤 You</b><br>{content}<br>'
                    f'<small style="opacity:0.7">{time_str}</small></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="assistant-msg"><b>🤖 AI</b><br>{content}<br>'
                    f'<small style="opacity:0.7">{time_str}</small></div>',
                    unsafe_allow_html=True,
                )

# ==================== 底部输入框 ====================
if st.session_state.current_session_id:
    st.markdown("---")
    with st.container():
        col_input, col_send = st.columns([6, 1])
        with col_input:
            user_input = st.text_area(
                "输入你的消息",
                placeholder="输入消息后点击发送，支持多轮对话...",
                label_visibility="collapsed",
                height=68,
                key="user_input",
            )
        with col_send:
            st.markdown("<br>", unsafe_allow_html=True)
            send_clicked = st.button(
                "📤 发送",
                use_container_width=True,
                type="primary",
                disabled=not st.session_state.current_session_id,
            )

        if send_clicked and user_input.strip():
            session_id = st.session_state.current_session_id
            message = user_input.strip()

            # 调用 API 发送消息
            with st.spinner("🤔 AI 思考中..."):
                reply = api_send_message(session_id, message)

            if reply:
                # 刷新消息列表和会话列表
                load_messages()
                st.session_state.need_refresh = True
                st.rerun()


# ==================== 底部状态栏 ====================
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"当前会话: {st.session_state.current_session_id or '无'}")
with col2:
    st.caption(f"消息数: {len(st.session_state.messages)}")
with col3:
    st.caption(f"后端: {API_BASE_URL}")

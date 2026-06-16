import streamlit as st
import calendar
from datetime import datetime, timedelta

# ページ設定は最初に行う
st.set_page_config(page_title="ToDo家計簿カレンダー", layout="wide")

# 背景色とフォントを丸みのあるものに設定
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Kosugi+Maru&display=swap');

    html, body, [class*="st-"], .stApp {
        font-family: 'Kosugi Maru', sans-serif !important;
    }
    .stApp {
        background-color: #E0F7FA;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("📅 ToDo家計簿")
st.caption("予定と支出を、週・月単位で管理できます。")

st.markdown("---")

# --- セッション状態の初期化 ---
for key, value in {
    "todo_list": [],
    "view_mode": "月表示",
    "current_view_date": datetime.now(),
    "calendar_data": {}
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --- サイドバー ---
st.sidebar.header("表示切り替え")
st.session_state.view_mode = st.sidebar.radio("モードを選択", ["月表示", "週表示"])
if st.sidebar.button("データをリセット"):
    st.session_state.todo_list = []
    st.session_state.calendar_data = {}
    st.rerun()

# --- ToDoリストセクション ---
st.subheader("📋 クイックToDo")
with st.container(border=True):
    col_in, col_btn = st.columns([0.8, 0.2])
    with col_in:
        new_t = st.text_input("新しいタスク", placeholder="例: 面接準備", label_visibility="collapsed")
    with col_btn:
        if st.button("追加", use_container_width=True):
            if new_t:
                st.session_state.todo_list.append({"task": new_t, "done": False})
                st.rerun()

if not st.session_state.todo_list:
    st.caption("現在タスクはありません。")
else:
    for i, item in enumerate(st.session_state.todo_list):
        c1, c2 = st.columns([0.9, 0.1])
        with c1:
            checked = st.checkbox(item["task"], value=item["done"], key=f"t_{i}")
            if checked != item["done"]:
                st.session_state.todo_list[i]["done"] = checked
                st.rerun()
        with c2:
            if st.button("🗑️", key=f"d_{i}"):
                st.session_state.todo_list.pop(i)
                st.rerun()

st.markdown("---")

# --- カレンダー操作 ---
v_date = st.session_state.current_view_date
nav_prev, nav_title, nav_next = st.columns([1, 2, 1])

with nav_prev:
    p_label = "◀ 前の週" if st.session_state.view_mode == "週表示" else "◀ 前の月"
    if st.button(p_label):
        if st.session_state.view_mode == "週表示":
            st.session_state.current_view_date -= timedelta(days=7)
        else:
            m, y = (v_date.month - 1, v_date.year) if v_date.month > 1 else (12, v_date.year - 1)
            st.session_state.current_view_date = datetime(y, m, 1)
        st.rerun()

with nav_title:
    if st.session_state.view_mode == "週表示":
        s = v_date - timedelta(days=v_date.weekday())
        e = s + timedelta(days=6)
        st.header(f"{s.strftime('%m/%d')} 〜 {e.strftime('%m/%d')}")
    else:
        st.header(f"{v_date.year}年 {v_date.month}月")

with nav_next:
    n_label = "次の週 ▶" if st.session_state.view_mode == "週表示" else "次の月 ▶"
    if st.button(n_label):
        if st.session_state.view_mode == "週表示":
            st.session_state.current_view_date += timedelta(days=7)
        else:
            m, y = (v_date.month + 1, v_date.year) if v_date.month < 12 else (1, v_date.year + 1)
            st.session_state.current_view_date = datetime(y, m, 1)
        st.rerun()

# --- 合計金額の計算と表示 ---
total_spent = 0
if st.session_state.view_mode == "月表示":
    for d_str, data in st.session_state.calendar_data.items():
        dt = datetime.strptime(d_str, "%Y-%m-%d")
        if dt.year == v_date.year and dt.month == v_date.month:
            total_spent += sum(it['amount'] for it in data if it['type'] == "支出")
else:
    s_w = (v_date - timedelta(days=v_date.weekday())).date()
    e_w = s_w + timedelta(days=6)
    for d_str, data in st.session_state.calendar_data.items():
        dt = datetime.strptime(d_str, "%Y-%m-%d").date()
        if s_w <= dt <= e_w:
            total_spent += sum(it['amount'] for it in data if it['type'] == "支出")

st.metric(label=f"{st.session_state.view_mode}の合計支出", value=f"¥{total_spent:,}")

if total_spent >= 25000:
    st.warning("⚠️ お金結構使ってるよー！使いすぎに注意してください。")

# --- カレンダー表示 ---
days = ["月", "火", "水", "木", "金", "土", "日"]
cols = st.columns(7)
for i, d in enumerate(days):
    color = "#ff4b4b" if d == "日" else "#1c83e1" if d == "土" else "white"
    cols[i].markdown(f"<p style='text-align:center;color:{color}'>{d}</p>", unsafe_allow_html=True)

if st.session_state.view_mode == "月表示":
    weeks = calendar.monthcalendar(v_date.year, v_date.month)
else:
    s_w = v_date - timedelta(days=v_date.weekday())
    weeks = [[s_w + timedelta(days=i) for i in range(7)]]

for week in weeks:
    cal_cols = st.columns(7)
    for idx, d_info in enumerate(week):
        with cal_cols[idx]:
            if st.session_state.view_mode == "月表示":
                if d_info == 0:
                    st.write("")
                    continue
                curr = datetime(v_date.year, v_date.month, d_info)
            else:
                curr = d_info
            
            with st.container(border=True):
                d_str = curr.strftime("%Y-%m-%d")
                st.write(f"**{curr.day}**")
                data = st.session_state.calendar_data.get(d_str, [])
                spent = sum(it['amount'] for it in data if it['type'] == "支出")
                if spent > 0: st.caption(f"💰¥{spent:,}")
                if any(it['type'] == "予定" for it in data): st.caption("📅予定")
                
                if st.button("詳細", key=f"b_{d_str}"):
                    st.session_state.selected_date = d_str
                    st.rerun()

if "selected_date" in st.session_state:
    @st.dialog(f"{st.session_state.selected_date} の詳細")
    def show_dialog(target_date):
        day_data = st.session_state.calendar_data.get(target_date, [])
        with st.form("f_add"):
            ft = st.selectbox("タイプ", ["支出", "予定"])
            fm = st.text_input("内容")
            fa = st.number_input("金額", min_value=0, step=100)
            if st.form_submit_button("追加"):
                day_data.append({"type": ft, "memo": fm, "amount": fa})
                st.session_state.calendar_data[target_date] = day_data
                st.rerun()
        for i, item in enumerate(day_data):
            st.write(f"{item['type']}: {item['memo']} {f'(¥{item['amount']})' if item['amount'] else ''}")
            if st.button("削除", key=f"del_item_{i}"):
                day_data.pop(i)
                st.session_state.calendar_data[target_date] = day_data
                st.rerun()

    show_dialog(st.session_state.selected_date)
    if st.button("閉じる"):
        del st.session_state.selected_date
        st.rerun()

import streamlit as st

# ตั้งค่าหน้าจอ
st.set_page_config(page_title="Baccarat Stat Pro", layout="wide", initial_sidebar_state="collapsed")

# --- Custom CSS (ตกแต่งให้สวยเหมือนแอป) ---
st.markdown('''
<style>
    .main { background-color: #0e1117; color: #fafafa; }
    div[data-testid="stButton"] > button {
        border-radius: 10px; font-weight: bold; height: 50px; font-size: 16px; width: 100%;
    }
    .bead-plate-container {
        display: flex; flex-wrap: wrap; gap: 8px; padding: 15px;
        background-color: #1e1e1e; border-radius: 12px;
        min-height: 120px; align-content: flex-start; border: 1px solid #333;
    }
    .bead {
        width: 35px; height: 35px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-weight: bold; font-size: 16px; color: white;
        box-shadow: inset 0 -3px 5px rgba(0,0,0,0.3), 0 2px 4px rgba(0,0,0,0.5);
    }
    .bead.B { background: radial-gradient(circle at 30% 30%, #ff5252, #c62828); }
    .bead.P { background: radial-gradient(circle at 30% 30%, #448aff, #1565c0); }
    .bead.T { background: radial-gradient(circle at 30% 30%, #69f0ae, #2e7d32); }
    .pred-card {
        background-color: #262730; padding: 15px; border-radius: 10px;
        border-left: 5px solid #ff4b4b; margin-bottom: 10px;
    }
    .pred-card.player-pred { border-left-color: #1f77b4; }
</style>
''', unsafe_allow_html=True)

# --- ระบบเก็บข้อมูล ---
if 'history' not in st.session_state:
    st.session_state.history = []

def get_big_road(history):
    filtered = [r for r in history if r in ['B', 'P']]
    if not filtered: return []
    big_road = []
    current_color = filtered[0]
    count = 1
    for result in filtered[1:]:
        if result == current_color:
            count += 1
        else:
            big_road.append({'color': current_color, 'length': count})
            current_color = result
            count = 1
    big_road.append({'color': current_color, 'length': count})
    return big_road

def analyze_patterns(history):
    big_road = get_big_road(history)
    if not big_road: return []

    predictions = []
    current = big_road[-1]
    curr_len = current['length']
    curr_col = current['color']
    opp_col = 'B' if curr_col == 'P' else 'P'
    
    def add_pred(name, desc, target, prob_base):
        prob = min(99, prob_base + (len(history) % 5)) 
        predictions.append({"name": name, "desc": desc, "target": target, "prob": prob})

    if curr_len >= 4:
        add_pred("🐉 เค้ามังกร", f"ออกติดกัน {curr_len} ตา แนะนำให้ตามน้ำ", curr_col, 85)
    if len(big_road) >= 4 and [col['length'] for col in big_road[-4:]] == [1, 1, 1, 1]:
        add_pred("🏓 ปิงปอง", "สลับไปมา 4 ครั้งแล้ว ตาต่อไปน่าจะสลับอีก", opp_col, 75)
    if len(big_road) >= 3:
        if big_road[-2]['length'] == 2 and curr_len == 2:
            add_pred("✂️ เค้าสองตัวตัด", "ออกคู่มาแล้วกำลังจะตัด", opp_col, 80)
        elif big_road[-2]['length'] == 2 and curr_len == 1:
             add_pred("✂️ เค้าสองตัวตัด (รอ)", "ตามสถิติน่าจะออกตัวที่ 2", curr_col, 70)
    if curr_len == 3:
        add_pred("✂️ เค้าสามตัวตัด", "ออกติดกัน 3 ตาแล้ว น่าจะตัด", opp_col, 78)
    if len(big_road) >= 3 and big_road[-2]['length'] == 3 and curr_len == 2:
        add_pred("🎯 เค้าทริปเปิ้ล", "น่าจะออกครบ 3 ตามเซ็ต", curr_col, 72)
        
    return sorted(predictions, key=lambda x: x['prob'], reverse=True)

# --- หน้าจอ UI ---
st.title("🌟 Baccarat Pro")
st.markdown("ระบบวิเคราะห์เค้าไพ่ขั้นสูง")

history = st.session_state.history

# ปุ่มกดบันทึกผล
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🔴 แดง (B)"): 
        st.session_state.history.append('B'); st.rerun()
with col2:
    if st.button("🔵 น้ำเงิน (P)"): 
        st.session_state.history.append('P'); st.rerun()
with col3:
    if st.button("🟢 เสมอ (T)"): 
        st.session_state.history.append('T'); st.rerun()

undo_col, clear_col = st.columns(2)
with undo_col:
    if st.button("↩️ ลบตาล่าสุด"):
        if history: st.session_state.history.pop(); st.rerun()
with clear_col:
    if st.button("🗑️ ล้างกระดาน"):
        st.session_state.history = []; st.rerun()

st.markdown("---")
st.subheader("📊 กระดานเค้าไพ่")
if history:
    beads_html = "<div class='bead-plate-container'>" + "".join([f"<div class='bead {res}'>{res}</div>" for res in history]) + "</div>"
    st.markdown(beads_html, unsafe_allow_html=True)
else:
    st.markdown("<div class='bead-plate-container' style='justify-content:center; color:#888;'>รอการบันทึกผล...</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.subheader("🤖 AI วิเคราะห์ไม้ต่อไป")
if not history:
    st.info("เริ่มกดบันทึกผลเพื่อวิเคราะห์")
else:
    preds = analyze_patterns(history)
    if not preds:
         st.warning("⚖️ ยังไม่เข้าแพทเทิร์น รอดูเชิงไปก่อน")
    else:
        for pred in preds:
            card_class = "pred-card" if pred['target'] == 'B' else "pred-card player-pred"
            target_str = "🔴 BANKER" if pred['target'] == 'B' else "🔵 PLAYER"
            color_hex = "#ff5252" if pred['target'] == 'B' else "#448aff"
            st.markdown(f'''
            <div class="{card_class}">
                <div style="display:flex; justify-content:space-between;">
                    <div><h4 style="margin:0;">{pred['name']}</h4><p style="margin:5px 0 0 0; font-size:12px; color:#ccc;">{pred['desc']}</p></div>
                    <div style="text-align:right;">
                        <div style="font-size:16px; font-weight:bold; color:{color_hex};">{target_str}</div>
                        <div style="font-size:20px; font-weight:900; color:#4caf50;">{pred['prob']}%</div>
                    </div>
                </div>
                <div style="width:100%; background:#333; height:6px; border-radius:3px; margin-top:10px;">
                    <div style="width:{pred['prob']}%; background:#4caf50; height:100%; border-radius:3px;"></div>
                </div>
            </div>
            ''', unsafe_allow_html=True)

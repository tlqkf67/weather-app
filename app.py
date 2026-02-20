import streamlit as st
import requests
import pandas as pd
import random
from datetime import datetime
from streamlit_js_eval import get_geolocation

# [필수 규칙] 1. API 키 설정
API_KEY = st.secrets["WEATHER_API_KEY"]
BASE_URL = "http://api.weatherapi.com/v1/forecast.json"

# 페이지 설정
st.set_page_config(page_title="Weather & LoL Meta", page_icon="🌤️", layout="wide")

# 디자인 스타일링 (CSS)
st.markdown("""
    <style>
    .stMetric { background-color: #1e1e24; border: 1px solid #c8aa6e; border-radius: 10px; padding: 15px; }
    .lol-card { border: 2px solid #c8aa6e; padding: 25px; border-radius: 15px; background-color: #010a13; color: #f0e6d2; margin-bottom: 30px; }
    .rank-header { color: #c89b3c; font-weight: bold; font-size: 1.8rem; margin-bottom: 15px; border-left: 5px solid #c89b3c; padding-left: 15px; }
    .win-title { color: #5383e8; font-weight: bold; font-size: 1.2rem; margin-bottom: 10px; }
    .fun-title { color: #e84057; font-weight: bold; font-size: 1.2rem; margin-bottom: 10px; }
    .item-box { background-color: #091428; border: 1px solid #333; padding: 10px; border-radius: 5px; margin-bottom: 5px; }
    ul { list-style-type: none; padding-left: 0; }
    li { margin-bottom: 5px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌤️ Global Weather & LoL Daily Meta")

# ---------------------------------------------------------
# [기능] 위치 및 라인 설정 (Side Bar)
# ---------------------------------------------------------
with st.sidebar:
    st.header("⚙️ 소환사 설정")
    
    # 13. 한국 전체 지역 선택 창
    kr_cities = ["직접 입력/GPS", "Seoul", "Busan", "Incheon", "Daegu", "Daejeon", "Gwangju", "Suwon", "Ulsan", "Sejong", "Jeju"]
    selected_kr = st.selectbox("🇰🇷 한국 지역 선택", kr_cities)
    
    # 11. 라인 선택 창
    user_lane = st.selectbox("🕹️ 플레이할 라인", ["탑", "정글", "미드", "원딜", "서폿"])
    
    st.write("---")
    # 1. GPS 위치 버튼
    st.write("📍 실시간 내 위치 사용")
    loc = get_geolocation()

# 검색어 결정
city_input = st.text_input("🔍 도시 이름 입력 (영문)", placeholder="ex) London, Tokyo, Seoul...")

query = None
if selected_kr != "직접 입력/GPS" and not city_input:
    query = selected_kr
elif city_input:
    query = city_input
elif loc:
    query = f"{loc['coords']['latitude']},{loc['coords']['longitude']}"

# ---------------------------------------------------------
# [기능] 날씨 분석 및 출력
# ---------------------------------------------------------
if query:
    params = {"key": API_KEY, "q": query, "days": 1, "lang": "ko"}
    data = requests.get(BASE_URL, params=params).json()
    
    curr = data['current']
    loc_info = data['location']
    astro = data['forecast']['forecastday'][0]['astro']
    temp = curr['temp_c']
    cond = curr['condition']['text']
    
    # 15. 영문 날씨 설명 및 테마 설정
    weather_desc = "Sunny"
    emoji = "☀️"
    if "비" in cond or "소나기" in cond: weather_desc, emoji = "Rainy", "☔"
    elif "눈" in cond: weather_desc, emoji = "Snowy", "☃️"
    elif "흐림" in cond or "구름" in cond: weather_desc, emoji = "Cloudy", "☁️"

    st.header(f"{loc_info['name']} {emoji}")
    st.subheader(f"Weather: {weather_desc} ({cond})")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"## {temp}°C")
        if temp >= 30: st.error("🥵 날씨가 너무 더워요! '리안드리'의 열기가 느껴집니다.")
        elif temp <= 5: st.info("🥶 날씨가 추워요! '서리불꽃' 건틀릿이 필요한 기온.")

    with col2:
        m1, m2, m3 = st.columns(3)
        m1.metric("체감 온도", f"{curr['feelslike_c']}°C")
        m2.metric("습도", f"{curr['humidity']}%")
        m3.metric("자외선", f"{curr['uv']}")
        st.write(f"🌙 **오늘 밤 달의 모양:** {astro['moon_phase']}")

    st.divider()

    # ---------------------------------------------------------
    # [아이디어] 날씨 기반 LoL 추천 (8~10, 12, 14, 16, 17번)
    # ---------------------------------------------------------
    st.header(f"🎮 오늘의 {user_lane} 추천 메타 (Seed: Daily)")
    
    # 14. 매일 새로운 추천 (날짜 + 라인 + 날씨 시드)
    random.seed(datetime.now().strftime("%Y%m%d") + user_lane + weather_desc)

    # 16. 공식 예능 빌드 DB (AP 계수가 있는 AD챔 등)
    # 형식: (챔피언, [정석룬3], [정석템3], [예능룬3], [예능템3])
    champions_db = {
        "Sunny": [
            ("야스오", ["치명적 속도", "승전보", "전설: 민첩함"], ["철갑궁", "무한의 대검", "몰락한 왕의 검"], ["신비로운 유성", "주문 작열", "깨달음"], ["리치베인", "내셔의 이빨", "라바돈의 죽음모자"]),
            ("미스 포츈", ["집중 공격", "침착", "전설: 핏빛 길"], ["징수의 총", "무한의 대검", "피바라기"], ["신비로운 유성", "마나순환 팔찌", "절대 집중"], ["리안드리의 고뇌", "대천사의 포옹", "공허의 지팡이"]),
            ("트린다미어", ["치명적 속도", "승전보", "전설: 민첩함"], ["나보리 신속검", "스태틱의 단검", "몰락한 왕의 검"], ["어둠의 수확", "돌발 일격", "보물 사냥꾼"], ["내셔의 이빨", "리치베인", "라바돈의 죽음모자"]),
            ("이즈리얼", ["정복자", "침착", "전설: 핏빛 길"], ["삼위일체", "무라마나", "세릴다의 원한"], ["선제공격", "마법의 신발", "외상"], ["루덴의 동반자", "리치베인", "대천사의 포옹"])
        ],
        "Rainy": [
            ("나미", ["콩콩이 소환", "마나순환 팔찌", "깨달음"], ["제국의 명령", "흐르는 물의 지팡이", "구원"], ["치명적 속도", "침착", "전설: 민첩함"], ["스태틱의 단검", "구인수의 격노검", "몰락한 왕의 검"]),
            ("피즈", ["감전", "돌발 일격", "보물 사냥꾼"], ["리치베인", "존야의 모래시계", "무덤꽃"], ["치명적 속도", "승전보", "전설: 민첩함"], ["내셔의 이빨", "균열 생성기", "태양불꽃 방패"]),
            ("볼리베어", ["치명적 속도", "승전보", "전설: 강인함"], ["내셔의 이빨", "균열 생성기", "선체파괴자"], ["착취의 손아귀", "보호막 강타", "소생"], ["강철심장", "거대한 히드라", "워모그의 갑옷"]),
            ("파이크", ["칼날비", "비열한 한 방", "좀비 와드"], ["요무무의 유령검", "기회", "밤의 끝자락"], ["여진", "생명의 샘", "뼈 방패"], ["강철심장", "종말의 겨울", "태양불꽃 방패"])
        ]
    }

    # Snowy/Cloudy는 Sunny/Rainy에서 랜덤 추출
    theme_key = "Rainy" if weather_desc == "Rainy" else "Sunny"
    pool = champions_db[theme_key]
    picks = random.sample(pool, min(3, len(pool)))

    # 추천 카드 출력
    for i, (champ, w_runes, w_items, f_runes, f_items) in enumerate(picks):
        rank_num = 3 - i
        st.markdown(f"""
        <div class="lol-card">
            <div class="rank-header">TOP {rank_num}: {champ}</div>
            <div style="display: flex; gap: 30px;">
                <div style="flex: 1;">
                    <h4 class="win-title">🏆 이기고 싶을 때 (정석)</h4>
                    <p><b>[정석 룬 3개]</b></p>
                    <div class="item-box">{' / '.join(w_runes)}</div>
                    <p><b>[정석 템트리]</b></p>
                    <div class="item-box">{' ➔ '.join(w_items)}</div>
                </div>
                <div style="flex: 1; border-left: 1px solid #444; padding-left: 20px;">
                    <h4 class="fun-title">🃏 재밌고 싶을 때 (공식 예능)</h4>
                    <p><b>[예능 룬 3개]</b></p>
                    <div class="item-box">{' / '.join(f_runes)}</div>
                    <p><b>[예능 템트리]</b></p>
                    <div class="item-box">{' ➔ '.join(f_items)}</div>
                </div>
            </div>
            <p style="margin-top: 15px; font-style: italic; font-size: 0.9rem; color: #888;">
                ※ {weather_desc} 날씨의 기운을 받은 오늘의 {user_lane} 추천 빌드입니다.
            </p>
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("사이드바에서 한국 지역을 선택하거나 도시를 입력해 주세요! GPS로 현재 위치를 볼 수도 있습니다.")
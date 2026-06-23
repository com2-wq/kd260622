import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt
import random

# restcountries API 기본 URL
API_URL_BASE = "https://restcountries.com/v3.1"

# --- 데이터 수집 및 처리 함수 ---

@st.cache_data(ttl=3600) # 데이터를 1시간 동안만 캐싱(저장)하여 오류 누적 방지
def get_all_country_names():
    """restcountries API에서 모든 국가 이름을 안전하게 가져옵니다."""
    url = f"{API_URL_BASE}/all"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        # 데이터가 정상적인 리스트 형태인지 안전하게 확인
        if isinstance(data, list):
            names = []
            for country in data:
                # 딕셔너리 형태가 맞는지, 'name'과 'common' 키가 있는지 꼼꼼히 확인
                if isinstance(country, dict) and 'name' in country and 'common' in country['name']:
                    names.append(country['name']['common'])
            return sorted(names)
        else:
            return []
    except Exception as e:
        st.error("현재 국가 API 서버와 통신이 원활하지 않습니다. 잠시 후 다시 시도해주세요.")
        return []

@st.cache_data(ttl=3600)
def get_country_data(country_name):
    """선택한 국가의 상세 정보를 안전하게 가져옵니다."""
    url = f"{API_URL_BASE}/name/{country_name}?fullText=true"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if isinstance(data, list) and len(data) > 0:
            country_info = data[0]
            return {
                "name": country_info.get('name', {}).get('common', 'N/A'),
                "flag_url": country_info.get('flags', {}).get('png', 'https://via.placeholder.com/150x100?text=No+Flag'),
                "capital": country_info.get('capital', ['N/A'])[0] if country_info.get('capital') else 'N/A',
                "population": country_info.get('population', 'N/A')
            }
        return None
    except Exception as e:
        return None

# --- 가상의 노령 인구 데이터 및 유망 분야 데이터베이스 ---

def generate_fake_senior_population_data(country_name):
    """(가상 데이터) 국가명에 따라 무작위로 65세 이상 인구 비율을 생성합니다."""
    random.seed(country_name) 
    senior_ratio = random.uniform(10, 35)
    return senior_ratio

JOB_RECOMMENDATIONS = {
    "초고령 사회 (20% 이상)": {
        "직업": ["간병인", "시니어 건강 운동 지도사", "치매 예방 전문가", "실버 하우징 컨설턴트"],
        "사업": ["시니어 전용 여가 시설", "원격 의료 서비스", "건강식품 배달", "시니어 교육 프로그램"],
        "색상": "red"
    },
    "고령 사회 (14~20% 미만)": {
        "직업": ["재정 상담사", "실버 라이프 플래너", "시니어 맞춤 여행 가이드", "건강 기능성 식품 연구원"],
        "사업": ["시니어 스마트 기기 개발", "커뮤니티 건강 관리 센터", "노후 주거 개발", "시니어 전용 쇼핑몰"],
        "색상": "orange"
    },
    "고령화 사회 (7~14% 미만)": {
        "직업": ["은퇴 준비 컨설턴트", "청년층 활성화 프로그램 운영자", "글로벌 무역 전문가", "혁신 기술 개발자"],
        "사업": ["건강 보험 및 재테크 상품", "시니어 취미 및 재취업 교육", "글로벌 관광 상품", "새로운 문화 및 기술 콘텐츠"],
        "색상": "green"
    },
    "비고령 사회 (7% 미만)": {
        "직업": ["스타트업 창업가", "IT 개발자", "교육 혁신가", "ESG 컨설턴트"],
        "사업": ["청년 주거 개발", "온라인 플랫폼 서비스", "에듀테크", "친환경 사업"],
        "색상": "blue"
    }
}

# --- 메인 앱 ---

def main():
    st.set_page_config(page_title="65세 이상 유망 분야 시각화", page_icon="🌎")

    st.title("🌎 65세 이상 유망 직업 및 사업 시각화 웹앱")
    st.markdown("restcountries API를 활용하여 전 세계 국가별 (가상) 노령 인구 분포와 이에 따른 유망 분야를 확인해보세요.")

    all_country_names = get_all_country_names()
    
    if not all_country_names:
        st.warning("국가 데이터를 불러오는 중입니다. 잠시 후 새로고침 해주세요.")
        return 

    selected_country_name = st.sidebar.selectbox("국가를 선택하세요", all_country_names)

    if selected_country_name:
        st.header(f" {selected_country_name} 국가 정보")

        country_data = get_country_data(selected_country_name)
        
        if country_data:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(country_data['flag_url'], caption=country_data['name'], width=150)
            with col2:
                st.write(f"**수도:** {country_data['capital']}")
                pop_display = f"{country_data['population']:,}명" if isinstance(country_data['population'], int) else "정보 없음"
                st.write(f"**인구:** {pop_display}")

            senior_ratio = generate_fake_senior_population_data(selected_country_name)
            
            st.subheader(" 65세 이상 인구 비율 시각화 (가상 데이터)")
            st.markdown("*이 데이터는 restcountries API에서 제공되지 않으므로, 국가별로 임의로 생성한 가상 데이터입니다.*")

            labels = ['65세 이상', '65세 미만']
            sizes = [senior_ratio, 100 - senior_ratio]
            colors = JobRecommendationsColor(senior_ratio), '#e0e0e0'
            explode = (0.1, 0)  

            fig, ax = plt.subplots(figsize=(6, 4))
            ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                    autopct='%1.1f%%', shadow=True, startangle=140)
            ax.axis('equal')  
            st.pyplot(fig)
            
            st.subheader(" 노령 인구 비율에 따른 유망 분야 추천")
            
            recommendation_info = get_job_recommendation_info(senior_ratio)
            recommendation_level = recommendation_info[0]
            recommendations = recommendation_info[1]

            if recommendations:
                st.info(f"선택한 국가의 (가상) 65세 이상 인구 비율은 **{senior_ratio:.1f}%**로, **{recommendation_level}**에 해당합니다. 이에 따라 다음과 같은 유망 분야를 제안합니다.")
                
                col_jobs, col_business = st.columns(2)
                with col_jobs:
                    st.write("** 추천 직업 (노후 준비):**")
                    for job in recommendations['직업']:
                        st.markdown(f"- {job}")
                with col_business:
                    st.write("** 추천 사업 (시장 기회):**")
                    for business in recommendations['사업']:
                        st.markdown(f"- {business}")
        else:
            st.error("해당 국가의 상세 정보를 가져올 수 없습니다.")

def get_job_recommendation_info(senior_ratio):
    if senior_ratio >= 20:
        return "초고령 사회", JOB_RECOMMENDATIONS["초고령 사회 (20% 이상)"]
    elif senior_ratio >= 14:
        return "고령 사회", JOB_RECOMMENDATIONS["고령 사회 (14~20% 미만)"]
    elif senior_ratio >= 7:
        return "고령화 사회", JOB_RECOMMENDATIONS["고령화 사회 (7~14% 미만)"]
    else:
        return "비고령 사회", JOB_RECOMMENDATIONS["비고령 사회 (7% 미만)"]

def JobRecommendationsColor(senior_ratio):
    info = get_job_recommendation_info(senior_ratio)
    return info[1]['색상']

if __name__ == "__main__":
    main()

import streamlit as st
import pandas as pd
import plotly.express as px

# 페이지 기본 설정
st.set_page_config(page_title="매장 손익 & 존폐 분석기", layout="wide")

def main():
    st.title("📊 매장 손익 정밀 분석 & 존폐 진단기")
    st.markdown("매장의 수치들을 왼쪽에 입력하면, **손익 분석, 시뮬레이션, 생존 전략**을 자동으로 시각화해 드립니다.")

    # ----------------------------------------
    # [사이드바] 데이터 입력 구간
    # ----------------------------------------
    st.sidebar.header("1. 매장 기본 정보")
    store_name = st.sidebar.text_input("매장명", value="대박 치킨 역삼점")
    
    st.sidebar.subheader("💰 매출 및 투자")
    monthly_sales = st.sidebar.number_input("월 평균 매출 (원)", value=35000000, step=100000)
    initial_investment = st.sidebar.number_input("초기 투자금 (시설+권리금)", value=80000000, step=1000000)
    
    st.sidebar.subheader("📉 변동비 (매출에 비례)")
    cogs_rate = st.sidebar.slider("재료비율 (원가율, %)", 0, 100, 38) / 100
    fees_rate = st.sidebar.slider("수수료율 (배달+카드, %)", 0, 50, 15) / 100
    
    st.sidebar.subheader("🏢 고정비 (매월 고정)")
    rent = st.sidebar.number_input("월 임대료", value=2500000, step=10000)
    labor_cost = st.sidebar.number_input("월 인건비", value=6000000, step=10000)
    utilities = st.sidebar.number_input("수도광열비/공과금", value=800000, step=5000)
    etc_fixed_cost = st.sidebar.number_input("기타 고정비 (통신/기장료 등)", value=500000, step=5000)
    
    st.sidebar.subheader("🚪 폐업/철수 관련")
    remaining_contract = st.sidebar.number_input("남은 계약 기간 (개월)", value=10)
    closing_cost = st.sidebar.number_input("폐업 예상 비용 (철거+위약금)", value=15000000, step=100000)
    
    # ----------------------------------------
    # [로직] 계산 수행
    # ----------------------------------------
    
    # 1. 비용 계산
    cogs = monthly_sales * cogs_rate
    fees = monthly_sales * fees_rate
    variable_costs = cogs + fees # 총 변동비
    
    fixed_costs = rent + labor_cost + utilities + etc_fixed_cost # 총 고정비
    total_costs = variable_costs + fixed_costs
    
    # 2. 이익 계산
    operating_income = monthly_sales - total_costs # 영업이익
    tax_rate = 0.033 # 3.3% 가정
    tax = max(0, operating_income * tax_rate)
    net_income = operating_income - tax # 순이익
    
    profit_margin = (net_income / monthly_sales * 100) if monthly_sales > 0 else 0

    # 3. 손익분기점(BEP)
    contribution_margin_ratio = (monthly_sales - variable_costs) / monthly_sales if monthly_sales > 0 else 0
    if contribution_margin_ratio > 0:
        bep_sales = fixed_costs / contribution_margin_ratio
        bep_percent = (monthly_sales / bep_sales * 100)
    else:
        bep_sales = 0
        bep_percent = 0
        
    # 4. ROI
    if net_income > 0:
        roi_months = initial_investment / net_income
    else:
        roi_months = 999 # 무한대 표현

    # ----------------------------------------
    # [메인 화면] 결과 출력
    # ----------------------------------------
    
    # 탭으로 화면 구분
    tab1, tab2, tab3, tab4 = st.tabs(["📋 요약 대시보드", "💸 비용 구조 분석", "📈 민감도 시뮬레이션", "🚨 존폐(생존) 진단"])

    # [Tab 1] 요약 대시보드
    with tab1:
        st.subheader(f"📌 {store_name} 경영 성적표")
        
        # 3단 컬럼 메트릭 표시
        col1, col2, col3 = st.columns(3)
        col1.metric("월 예상 매출", f"{monthly_sales:,.0f}원")
        col2.metric("영업 이익", f"{operating_income:,.0f}원", delta_color="normal")
        col3.metric("순이익 (세후)", f"{net_income:,.0f}원", 
                    delta=f"{profit_margin:.1f}% (마진율)")
        
        st.divider()
        
        col4, col5 = st.columns(2)
        with col4:
            st.info(f"**손익분기점 매출: {bep_sales:,.0f}원**")
            if bep_sales > 0:
                # 게이지 바 시각화 (진행률)
                prog = min(monthly_sales / bep_sales, 1.0)
                st.progress(prog, text=f"현재 매출은 손익분기점의 {bep_percent:.1f}% 수준입니다.")
        
        with col5:
            if roi_months != 999:
                st.success(f"**투자금 회수 예상: 약 {roi_months:.1f}개월**")
                st.write(f"({roi_months/12:.1f}년 소요 예정)")
            else:
                st.error("**투자금 회수 불가 (현재 적자 상태)**")

    # [Tab 2] 비용 구조 분석 (차트)
    with tab2:
        st.subheader("돈이 어디로 나가고 있나요?")
        
        # 데이터프레임 생성
        cost_data = pd.DataFrame({
            '항목': ['재료비', '수수료', '임대료', '인건비', '공과금/기타', '순이익'],
            '금액': [cogs, fees, rent, labor_cost, utilities+etc_fixed_cost, net_income if net_income > 0 else 0]
        })
        
        # 파이 차트 (Plotly)
        fig = px.pie(cost_data, values='금액', names='항목', title='매출 대비 비용/이익 구성', hole=0.4)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
        
        st.write("※ 순이익이 적자인 경우 그래프에 이익은 표시되지 않습니다.")

    # [Tab 3] 민감도 시뮬레이션
    with tab3:
        st.subheader("매출이 변하면 내 이익은 어떻게 될까?")
        
        # 시뮬레이션 데이터 생성
        sim_data = []
        sales_ranges = [-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3] # -30% ~ +30%
        
        for r in sales_ranges:
            s_sales = monthly_sales * (1 + r)
            s_vars = s_sales * (cogs_rate + fees_rate)
            s_profit = s_sales - s_vars - fixed_costs
            sim_data.append({
                "매출변동": f"{r*100:+.0f}%",
                "예상매출": s_sales,
                "예상영업이익": s_profit,
                "상태": "흑자" if s_profit > 0 else "적자"
            })
            
        df_sim = pd.DataFrame(sim_data)
        
        # 차트 그리기
        fig_sim = px.bar(df_sim, x="매출변동", y="예상영업이익", color="상태", 
                         text_auto='.2s', title="매출 변동 시 영업이익 변화 추이",
                         color_discrete_map={"흑자": "blue", "적자": "red"})
        st.plotly_chart(fig_sim, use_container_width=True)
        
        # 표로 보기
        st.dataframe(df_sim.style.format({"예상매출": "{:,.0f}", "예상영업이익": "{:,.0f}"}))

    # [Tab 4] 존폐 진단
    with tab4:
        st.subheader("🛑 존폐 결정 (Exit Strategy)")
        
        future_pl = net_income * remaining_contract
        
        # 진단 로직
        if net_income > 0:
            if roi_months <= 24:
                st.success("## ✅ 매우 양호 (유지 추천)")
                st.write(f"투자금이 {roi_months:.1f}개월 내에 회수될 전망입니다. 현재 상태를 유지하며 매출 증대에 집중하세요.")
            else:
                st.warning("## ⚠️ 양호하나 개선 필요")
                st.write(f"흑자지만 투자 회수에 {roi_months/12:.1f}년이 걸립니다. 고정비를 줄이거나 매출을 더 늘려야 합니다.")
        else:
            loss_maintain = abs(future_pl) # 유지 시 손실
            cost_close = closing_cost # 폐업 비용
            
            col_a, col_b = st.columns(2)
            col_a.metric("계약 만료까지 버티면 (누적 손실)", f"-{loss_maintain:,.0f}원")
            col_b.metric("지금 당장 폐업하면 (폐업 비용)", f"-{cost_close:,.0f}원")
            
            st.divider()
            
            if loss_maintain > cost_close:
                st.error("## 🚨 폐업 권장 (손절매 구간)")
                st.write("남은 기간 영업을 해서 까먹는 돈이, 지금 위약금을 물고 나가는 돈보다 더 큽니다.")
                st.write("➡️ **빠른 폐업이 손해를 줄이는 길입니다.**")
            else:
                st.warning("## 🚧 조건부 유지 (존버 구간)")
                st.write("적자 상태지만, 지금 폐업하는 비용(위약금 등)이 너무 큽니다.")
                st.write("➡️ **계약 만료까지 버티거나, 권리금을 낮춰 양수인을 찾는 것이 유리합니다.**")

if __name__ == "__main__":
    main()
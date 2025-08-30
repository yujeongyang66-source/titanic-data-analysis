#######################
# Import libraries
import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px

#######################
# Page configuration
st.set_page_config(
    page_title="Titanic Survival Dashboard",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded"
)

alt.themes.enable("default")

#######################
# CSS styling
st.markdown("""
<style>

[data-testid="block-container"] {
    padding-left: 2rem;
    padding-right: 2rem;
    padding-top: 1rem;
    padding-bottom: 0rem;
    margin-bottom: -7rem;
}

/* Metric 카드 스타일 수정 */
[data-testid="stMetric"] {
    background-color: white; /* 흰색 배경 */
    color: black;             /* 글씨는 검정 */
    text-align: center;
    padding: 15px 0;
    border-radius: 10px;
    border: 1px solid #ddd;
    box-shadow: 0px 2px 5px rgba(0,0,0,0.1);
}

[data-testid="stMetricLabel"] {
  display: flex;
  justify-content: center;
  align-items: center;
  font-weight: bold;
}

[data-testid="stMetricDeltaIcon-Up"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

[data-testid="stMetricDeltaIcon-Down"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

</style>
""", unsafe_allow_html=True)


#######################
# Load data
df_reshaped = pd.read_csv('titanic.csv')


#######################
# Sidebar
with st.sidebar:
    st.title("🚢 Titanic Survival Dashboard")

    # 생존 여부 선택
    survived_filter = st.radio(
        "생존 여부 선택",
        options=[None, 0, 1],
        format_func=lambda x: "전체" if x is None else ("사망(0)" if x == 0 else "생존(1)"),
        index=0
    )

    # 성별 선택
    sex_filter = st.multiselect(
        "성별 선택",
        options=df_reshaped['Sex'].unique(),
        default=df_reshaped['Sex'].unique()
    )

    # 객실 등급 선택
    pclass_filter = st.multiselect(
        "객실 등급 선택 (Pclass)",
        options=sorted(df_reshaped['Pclass'].unique()),
        default=sorted(df_reshaped['Pclass'].unique())
    )

    # 승선 항구 선택
    embarked_filter = st.multiselect(
        "승선 항구 선택 (Embarked)",
        options=df_reshaped['Embarked'].dropna().unique(),
        default=df_reshaped['Embarked'].dropna().unique()
    )

    # 테마 색상 선택
    theme_filter = st.selectbox(
        "차트 색상 테마 선택",
        options=["blues", "viridis", "plasma", "magma", "inferno"],
        index=0
    )


#######################
# Dashboard Main Panel
col = st.columns((1.5, 4.5, 2), gap='medium')

with col[0]:
    st.markdown("### 📊 요약 지표")

    # 필터링 적용
    df_filtered = df_reshaped.copy()
    if survived_filter is not None:
        df_filtered = df_filtered[df_filtered['Survived'] == survived_filter]
    df_filtered = df_filtered[df_filtered['Sex'].isin(sex_filter)]
    df_filtered = df_filtered[df_filtered['Pclass'].isin(pclass_filter)]
    df_filtered = df_filtered[df_filtered['Embarked'].isin(embarked_filter)]

    # 지표 계산
    total_passengers = len(df_filtered)
    survived_count = df_filtered['Survived'].sum()
    survival_rate = survived_count / total_passengers * 100 if total_passengers > 0 else 0
    avg_age = df_filtered['Age'].mean()
    avg_fare = df_filtered['Fare'].mean()

    # Metric 카드 표시
    st.metric("총 탑승객 수", f"{total_passengers:,}")
    st.metric("생존자 수", f"{survived_count:,}", f"{survival_rate:.1f}%")
    st.metric("평균 나이", f"{avg_age:.1f} 세" if not pd.isna(avg_age) else "N/A")
    st.metric("평균 운임", f"${avg_fare:.2f}" if not pd.isna(avg_fare) else "N/A")

    st.markdown("---")

    # 성별별 생존율 도넛 차트
    st.markdown("#### 성별별 생존율")
    sex_survival = df_filtered.groupby("Sex")["Survived"].mean().reset_index()
    sex_survival["SurvivalRate"] = sex_survival["Survived"] * 100
    fig_sex = px.pie(
        sex_survival,
        names="Sex",
        values="SurvivalRate",
        hole=0.5,
        color="Sex",
        color_discrete_sequence=px.colors.sequential.Blues
    )
    st.plotly_chart(fig_sex, use_container_width=True)

    # 등급별 생존율 도넛 차트
    st.markdown("#### 객실 등급별 생존율")
    pclass_survival = df_filtered.groupby("Pclass")["Survived"].mean().reset_index()
    pclass_survival["SurvivalRate"] = pclass_survival["Survived"] * 100
    fig_pclass = px.pie(
        pclass_survival,
        names="Pclass",
        values="SurvivalRate",
        hole=0.5,
        color="Pclass",
        color_discrete_sequence=px.colors.sequential.Viridis
    )
    st.plotly_chart(fig_pclass, use_container_width=True)

with col[1]:
    st.markdown("### 🗺 생존 패턴 시각화")

    # -----------------------
    # 1. 연령대별 & 객실등급별 생존율 히트맵
    # -----------------------
    st.markdown("#### 연령대별 · 객실등급별 생존율 히트맵")

    # 연령대 구간 생성
    df_filtered['AgeGroup'] = pd.cut(
        df_filtered['Age'],
        bins=[0, 10, 20, 30, 40, 50, 60, 70, 80],
        labels=["0-9", "10-19", "20-29", "30-39",
                "40-49", "50-59", "60-69", "70-79"]
    )

    heatmap_data = df_filtered.groupby(["AgeGroup", "Pclass"])["Survived"].mean().reset_index()
    heatmap_data["SurvivalRate"] = heatmap_data["Survived"] * 100

    fig_heatmap = px.density_heatmap(
        heatmap_data,
        x="Pclass",
        y="AgeGroup",
        z="SurvivalRate",
        color_continuous_scale=theme_filter,
        text_auto=".1f"
    )
    fig_heatmap.update_layout(
        xaxis_title="객실 등급 (Pclass)",
        yaxis_title="연령대",
        coloraxis_colorbar=dict(title="생존율 %")
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

    st.markdown("---")

    # -----------------------
    # 2. 승선 항구별 인원수 & 생존율 막대그래프
    # -----------------------
    st.markdown("#### 승선 항구별 인원수와 생존율")

    embarked_stats = df_filtered.groupby("Embarked").agg(
        인원수=("PassengerId", "count"),
        생존율=("Survived", "mean")
    ).reset_index()
    embarked_stats["생존율"] = embarked_stats["생존율"] * 100

    fig_embarked = px.bar(
        embarked_stats,
        x="Embarked",
        y="인원수",
        color="생존율",
        color_continuous_scale=theme_filter,
        text=embarked_stats["생존율"].map(lambda x: f"{x:.1f}%")
    )
    fig_embarked.update_layout(
        xaxis_title="승선 항구 (Embarked)",
        yaxis_title="탑승객 수",
        coloraxis_colorbar=dict(title="생존율 %")
    )
    st.plotly_chart(fig_embarked, use_container_width=True)

with col[2]:
    st.markdown("### 📑 상세 정보")

    # -----------------------
    # 1. Top 그룹 (성별·등급별 생존율 상위순위)
    # -----------------------
    st.markdown("#### Top Groups (생존율 상위)")

    top_groups = (
        df_filtered.groupby(["Sex", "Pclass"])
        .agg(생존율=("Survived", "mean"), 인원수=("PassengerId", "count"))
        .reset_index()
    )
    top_groups["생존율"] = top_groups["생존율"] * 100
    top_groups = top_groups.sort_values("생존율", ascending=False).head(5)

    st.table(top_groups)

    st.markdown("---")

    # -----------------------
    # 2. About 패널
    # -----------------------
    with st.expander("ℹ️ About this dashboard"):
        st.markdown("""
        **데이터 출처:** [Kaggle Titanic Dataset](https://www.kaggle.com/c/titanic)

        **지표 설명:**
        - Survived = 1 → 생존, 0 → 사망
        - Pclass = 객실 등급 (1=1등석, 2=2등석, 3=3등석)
        - Sex = 성별
        - Embarked = 승선 항구 (C=Cherbourg, Q=Queenstown, S=Southampton)

        **대시보드 목적:**
        - Titanic 탑승객의 생존에 영향을 미친 요인을 탐색
        - 성별·등급·승선항구별 생존율 비교
        - 그룹별 생존 패턴 분석
        """)


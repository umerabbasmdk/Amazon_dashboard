import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ─────────────────────────────────────
# PAGE SETTINGS
# ─────────────────────────────────────
st.set_page_config(
    page_title="Amazon Sales Dashboard",
    page_icon="🛒",
    layout="wide"
)

# ─────────────────────────────────────
# TITLE
# ─────────────────────────────────────
st.markdown("""
    <h1 style='text-align:center; color:#FF6600;'>
        🛒 Amazon Sales Data Analysis Dashboard
    </h1>
    <p style='text-align:center; color:gray; font-size:18px;'>
        Interactive Business Intelligence Dashboard — Python & Streamlit
    </p>
    <hr>
""", unsafe_allow_html=True)

# ─────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('Amazon_2_Raw.csv')
    df.columns = df.columns.str.strip()
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Ship Date']  = pd.to_datetime(df['Ship Date'])
    df['Year']       = df['Order Date'].dt.year
    df['Month']      = df['Order Date'].dt.month
    df[['Country','City','State']] = df['Geography'].str.split(',', expand=True)
    df['City']  = df['City'].str.strip()
    df['State'] = df['State'].str.strip()
    return df

df = load_data()

# ─────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg",
    width=120
)
st.sidebar.title("🔎 Filters")

# Year filter
years = sorted(df['Year'].unique())
selected_years = st.sidebar.multiselect(
    "Select Year", years, default=years
)

# Category filter
categories = sorted(df['Category'].unique())
selected_cats = st.sidebar.multiselect(
    "Select Category", categories, default=categories
)

# Apply filters
df_filtered = df[
    (df['Year'].isin(selected_years)) &
    (df['Category'].isin(selected_cats))
]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Total Orders:** {len(df_filtered):,}")
st.sidebar.markdown(f"**Total Sales:** ${df_filtered['Sales'].sum():,.2f}")
st.sidebar.markdown(f"**Total Profit:** ${df_filtered['Profit'].sum():,.2f}")

# ─────────────────────────────────────
# TOP METRICS
# ─────────────────────────────────────
st.markdown("### 📊 Key Metrics")
col1, col2, col3, col4 = st.columns(4)

col1.metric("🛒 Total Orders",   f"{len(df_filtered):,}")
col2.metric("💰 Total Sales",    f"${df_filtered['Sales'].sum():,.0f}")
col3.metric("📈 Total Profit",   f"${df_filtered['Profit'].sum():,.0f}")
col4.metric("📦 Total Quantity", f"{int(df_filtered['Quantity'].sum()):,}")

st.markdown("---")

# ─────────────────────────────────────
# TABS
# ─────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📦 Sales by Category",
    "📈 Sales Over Time",
    "🏙️ Top Cities",
    "🔍 Product Analysis"
])

# ── TAB 1: SALES BY CATEGORY ──
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💰 Total Sales by Category")
        cat_sales = df_filtered.groupby('Category')['Sales'].sum().sort_values(ascending=False)
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.barplot(x=cat_sales.values, y=cat_sales.index, palette='Oranges_r', ax=ax)
        ax.set_xlabel("Total Sales ($)")
        ax.set_title("Sales by Category")
        for i, v in enumerate(cat_sales.values):
            ax.text(v + 100, i, f'${v:,.0f}', va='center', fontsize=8)
        st.pyplot(fig)

    with col2:
        st.subheader("📈 Total Profit by Category")
        cat_profit = df_filtered.groupby('Category')['Profit'].sum().sort_values(ascending=False)
        colors = ['green' if x > 0 else 'red' for x in cat_profit.values]
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        ax2.barh(cat_profit.index, cat_profit.values, color=colors)
        ax2.axvline(x=0, color='black', linewidth=1)
        ax2.set_xlabel("Total Profit ($)")
        ax2.set_title("Profit by Category (Green=Profit, Red=Loss)")
        st.pyplot(fig2)

    st.subheader("🥧 Orders Share by Category")
    cat_count = df_filtered['Category'].value_counts()
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    ax3.pie(cat_count.values, labels=cat_count.index,
            autopct='%1.1f%%', startangle=140,
            colors=sns.color_palette('Set3', len(cat_count)))
    ax3.set_title("Orders by Category")
    st.pyplot(fig3)

# ── TAB 2: SALES OVER TIME ──
with tab2:
    st.subheader("📈 Sales Over Years")
    yearly = df_filtered.groupby('Year')['Sales'].sum()
    fig4, ax4 = plt.subplots(figsize=(10, 5))
    ax4.plot(yearly.index, yearly.values,
             marker='o', linewidth=2.5, color='orange', markersize=10)
    ax4.fill_between(yearly.index, yearly.values, alpha=0.2, color='orange')
    for x, y in zip(yearly.index, yearly.values):
        ax4.text(x, y + 500, f'${y:,.0f}', ha='center', fontsize=10, fontweight='bold')
    ax4.set_title("Yearly Sales Trend")
    ax4.set_xlabel("Year")
    ax4.set_ylabel("Total Sales ($)")
    ax4.set_xticks(yearly.index)
    st.pyplot(fig4)

    st.subheader("📅 Monthly Sales Trend")
    monthly = df_filtered.groupby(['Year','Month'])['Sales'].sum().reset_index()
    monthly['Date'] = pd.to_datetime(monthly[['Year','Month']].assign(DAY=1))
    fig5, ax5 = plt.subplots(figsize=(12, 5))
    ax5.plot(monthly['Date'], monthly['Sales'],
             color='darkorange', linewidth=1.5)
    ax5.set_title("Monthly Sales Trend")
    ax5.set_xlabel("Date")
    ax5.set_ylabel("Sales ($)")
    plt.xticks(rotation=45)
    st.pyplot(fig5)

# ── TAB 3: TOP CITIES ──
with tab3:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏙️ Top 10 Cities by Sales")
        top_cities = df_filtered.groupby('City')['Sales'].sum().sort_values(ascending=False).head(10)
        fig6, ax6 = plt.subplots(figsize=(8, 6))
        sns.barplot(x=top_cities.values, y=top_cities.index, palette='YlOrRd_r', ax=ax6)
        ax6.set_xlabel("Total Sales ($)")
        ax6.set_title("Top 10 Cities by Sales")
        st.pyplot(fig6)

    with col2:
        st.subheader("🏙️ Top 10 Cities by Profit")
        top_cities_profit = df_filtered.groupby('City')['Profit'].sum().sort_values(ascending=False).head(10)
        fig7, ax7 = plt.subplots(figsize=(8, 6))
        sns.barplot(x=top_cities_profit.values, y=top_cities_profit.index, palette='Greens_r', ax=ax7)
        ax7.set_xlabel("Total Profit ($)")
        ax7.set_title("Top 10 Cities by Profit")
        st.pyplot(fig7)

# ── TAB 4: PRODUCT ANALYSIS ──
with tab4:
    st.subheader("🏆 Top 10 Most Profitable Products")
    top_products = df_filtered.groupby('Product Name')['Profit'].sum().sort_values(ascending=False).head(10)
    fig8, ax8 = plt.subplots(figsize=(10, 6))
    sns.barplot(x=top_products.values, y=top_products.index, palette='Greens_r', ax=ax8)
    ax8.set_xlabel("Total Profit ($)")
    ax8.set_title("Top 10 Most Profitable Products")
    st.pyplot(fig8)

    st.subheader("💸 Sales vs Profit")
    fig9, ax9 = plt.subplots(figsize=(10, 5))
    colors = ['green' if p > 0 else 'red' for p in df_filtered['Profit']]
    ax9.scatter(df_filtered['Sales'], df_filtered['Profit'],
                c=colors, alpha=0.5, s=30)
    ax9.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax9.set_xlabel("Sales ($)")
    ax9.set_ylabel("Profit ($)")
    ax9.set_title("Sales vs Profit (Green=Profit, Red=Loss)")
    st.pyplot(fig9)

    st.subheader("🔥 Correlation Heatmap")
    fig10, ax10 = plt.subplots(figsize=(6, 4))
    corr = df_filtered[['Sales','Quantity','Profit']].corr()
    sns.heatmap(corr, annot=True, fmt=".2f",
                cmap='coolwarm', ax=ax10, square=True)
    ax10.set_title("Correlation: Sales, Quantity & Profit")
    st.pyplot(fig10)

    st.subheader("📋 Raw Data")
    st.dataframe(df_filtered.head(50), use_container_width=True)
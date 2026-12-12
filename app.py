
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="University Expenses Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f8f9fc;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e6e6e6;
}

h1 {
    color: #253858;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    df = pd.read_csv("cleaned_students_expenses.csv")

    df.columns = (
        df.columns.str.strip().str.lower()
    )

    df['age'] = pd.to_numeric(
        df['age'], errors='coerce'
    )

    df['monthly_expenses'] = pd.to_numeric(
        df['monthly_expenses'], errors='coerce'
    )

    return df


try:
    df = load_data()

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()


# ==========================================
# HEADER
# ==========================================

st.title("University Students Monthly Expenses")
st.markdown(
    "### Interactive Survey Analytics Dashboard"
)

st.caption(
    "Explore student demographics, lifestyle choices, "
    "and monthly spending patterns."
)

st.divider()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Filters")

filtered_df = df.copy()


def categorical_filter(data, column, label):

    options = sorted(
        data[column].dropna().astype(str).unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options,
        default=options
    )

    return selected


filter_columns = [
    ('gender', 'Gender'),
    ('study_year', 'Study Year'),
    ('living', 'Living Arrangement'),
    ('scholarship', 'Scholarship'),
    ('part_time_job', 'Part-Time Job'),
    ('transporting', 'Transportation'),
    ('smoking', 'Smoking'),
    ('drinks', 'Drinks'),
    ('games_and_hobbies', 'Games & Hobbies'),
    ('cosmetics_and_self_care', 'Cosmetics & Self-care'),
    ('monthly_subscription', 'Monthly Subscription')
]

for column, label in filter_columns:

    if column in filtered_df.columns:

        selected_values = categorical_filter(
            filtered_df,
            column,
            label
        )

        filtered_df = filtered_df[
            filtered_df[column].astype(str).isin(selected_values)
        ]


# Age filter
if filtered_df['age'].notna().any():

    min_age = int(filtered_df['age'].min())
    max_age = int(filtered_df['age'].max())

    if min_age < max_age:

        age_range = st.sidebar.slider(
            "Age Range",
            min_value=min_age,
            max_value=max_age,
            value=(min_age, max_age)
        )

        filtered_df = filtered_df[
            filtered_df['age'].between(
                age_range[0],
                age_range[1]
            ) | filtered_df['age'].isna()
        ]


# Expense filter
if filtered_df['monthly_expenses'].notna().any():

    min_expense = float(
        filtered_df['monthly_expenses'].min()
    )

    max_expense = float(
        filtered_df['monthly_expenses'].max()
    )

    if min_expense < max_expense:

        expense_range = st.sidebar.slider(
            "Monthly Expense Range ($)",
            min_value=min_expense,
            max_value=max_expense,
            value=(min_expense, max_expense)
        )

        filtered_df = filtered_df[
            filtered_df['monthly_expenses'].between(
                expense_range[0],
                expense_range[1]
            )
        ]


st.sidebar.divider()

if st.sidebar.button("Reset All Filters"):
    st.rerun()


# ==========================================
# EMPTY DATA CHECK
# ==========================================

if filtered_df.empty:

    st.warning("No records match the selected filters.")
    st.stop()


# ==========================================
# KEY PERFORMANCE INDICATORS
# ==========================================

total_students = len(filtered_df)

average_expense = filtered_df[
    'monthly_expenses'
].mean()

median_expense = filtered_df[
    'monthly_expenses'
].median()

total_expense = filtered_df[
    'monthly_expenses'
].sum()


st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Students",
    f"{total_students:,}"
)

col2.metric(
    "Average Monthly Expense",
    f"${average_expense:,.2f}"
)

col3.metric(
    "Median Monthly Expense",
    f"${median_expense:,.2f}"
)

col4.metric(
    "Total Expenses",
    f"${total_expense:,.2f}"
)


st.divider()


# ==========================================
# SECTION 1: DEMOGRAPHICS
# ==========================================

st.header("1. Student Demographics")

col1, col2 = st.columns(2)


with col1:

    gender_data = filtered_df[
        'gender'
    ].value_counts().reset_index()

    gender_data.columns = ['Gender', 'Students']

    fig = px.pie(
        gender_data,
        names='Gender',
        values='Students',
        hole=0.45,
        title='Gender Distribution'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    year_data = filtered_df[
        'study_year'
    ].value_counts().reset_index()

    year_data.columns = ['Study Year', 'Students']

    fig = px.bar(
        year_data,
        x='Study Year',
        y='Students',
        color='Study Year',
        title='Students by Study Year'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# SECTION 2: EXPENSE ANALYSIS
# ==========================================

st.divider()

st.header("2. Monthly Expense Analysis")

col1, col2 = st.columns(2)


with col1:

    fig = px.histogram(
        filtered_df,
        x='monthly_expenses',
        nbins=30,
        marginal='box',
        title='Monthly Expense Distribution',
        color_discrete_sequence=['#636EFA']
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    fig = px.box(
        filtered_df,
        x='gender',
        y='monthly_expenses',
        color='gender',
        title='Expenses by Gender'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# SECTION 3: LIVING ARRANGEMENTS
# ==========================================

st.divider()

st.header("3. Living Arrangement Analysis")

living_data = filtered_df.groupby(
    'living',
    observed=True
)['monthly_expenses'].mean().reset_index()

fig = px.bar(
    living_data,
    x='living',
    y='monthly_expenses',
    color='living',
    text_auto='.2f',
    title='Average Expenses by Living Arrangement'
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==========================================
# SECTION 4: AGE ANALYSIS
# ==========================================

st.divider()

st.header("4. Age and Expense Relationship")

fig = px.scatter(
    filtered_df,
    x='age',
    y='monthly_expenses',
    color='gender',
    hover_data=['study_year', 'living'],
    title='Age vs Monthly Expenses',
    trendline='ols'
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==========================================
# SECTION 5: LIFESTYLE ANALYSIS
# ==========================================

st.divider()

st.header("5. Lifestyle and Spending Patterns")

lifestyle_columns = [
    'scholarship',
    'part_time_job',
    'transporting',
    'smoking',
    'drinks',
    'games_and_hobbies',
    'cosmetics_and_self_care',
    'monthly_subscription'
]

selected_category = st.selectbox(
    "Select a lifestyle category",
    lifestyle_columns
)

lifestyle_data = filtered_df.groupby(
    selected_category,
    observed=True
)['monthly_expenses'].mean().reset_index()

fig = px.bar(
    lifestyle_data,
    x=selected_category,
    y='monthly_expenses',
    color=selected_category,
    text_auto='.2f',
    title=f'Average Expenses by {selected_category}'
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==========================================
# SECTION 6: COMPARATIVE ANALYSIS
# ==========================================

st.divider()

st.header("6. Comparative Analysis")

comparison_category = st.selectbox(
    "Choose a category for comparison",
    [
        'gender',
        'study_year',
        'living',
        'scholarship',
        'part_time_job',
        'transporting'
    ]
)

comparison_data = filtered_df.groupby(
    comparison_category,
    observed=True
)['monthly_expenses'].agg(
    ['mean', 'median', 'count']
).reset_index()

comparison_data.columns = [
    'Category',
    'Average Expense',
    'Median Expense',
    'Student Count'
]

st.dataframe(
    comparison_data,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# SECTION 7: RAW DATA
# ==========================================

st.divider()

st.header("7. Survey Dataset")

st.write(
    f"Showing {len(filtered_df)} records "
    f"out of {len(df)} original records."
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# DOWNLOAD FILTERED DATA
# ==========================================

csv = filtered_df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Download Filtered Dataset",
    data=csv,
    file_name="filtered_student_expenses.csv",
    mime="text/csv"
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "University Students Monthly Expenses | "
    "Interactive Survey Analytics Dashboard"
)

st.caption(
    "Developed using Python, Pandas, Streamlit and Plotly."
)

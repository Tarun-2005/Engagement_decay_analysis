import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# — Sidebar for file upload —
st.sidebar.header("Upload Your Dataset")
uploaded_file = st.sidebar.file_uploader("Upload your .xlsx file", type="xlsx")

# Default path if no file is uploaded
default_path = r"social_media_engagement_data.xlsx"

@st.cache_data
def load_data(file_path):
    if uploaded_file:
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_excel(file_path)

    df['Post Timestamp'] = pd.to_datetime(df['Post Timestamp'], format='%d-%m-%Y %H:%M', errors='coerce')
    df['Post Date'] = df['Post Timestamp'].dt.date
    df['Post Hour'] = df['Post Timestamp'].dt.hour
    df['Day of Week'] = df['Post Timestamp'].dt.day_name()
    return df

df = load_data(default_path)

# — Sidebar Filters —
st.sidebar.header("Filters")
platforms = df['Platform'].unique().tolist()
selected_platforms = st.sidebar.multiselect("Platform", platforms, default=platforms)

post_types = df['Post Type'].unique().tolist()
selected_post_types = st.sidebar.multiselect("Post Type", post_types, default=post_types)

dmin, dmax = df['Post Date'].min(), df['Post Date'].max()
start_date, end_date = st.sidebar.date_input("Select Date Range", [dmin, dmax], min_value=dmin, max_value=dmax)

filtered_data = df[
    (df['Platform'].isin(selected_platforms)) &
    (df['Post Type'].isin(selected_post_types)) &
    (df['Post Date'] >= start_date) &
    (df['Post Date'] <= end_date)
]

# — Toggle Option —
view_mode = st.radio("Choose View Mode", ["📁 Tabs View", "📜 Scroll View"])

def plot_engagement_decay():
    st.subheader("📉 Engagement Decay Over Time")
    daily_engagement = filtered_data.groupby('Post Date')['Engagement Rate'].mean().reset_index().sort_values('Post Date')
    st.line_chart(daily_engagement.set_index('Post Date'))

def plot_hourly_engagement():
    st.subheader("⏰ Average Engagement by Hour")
    hourly = filtered_data.groupby('Post Hour')['Engagement Rate'].mean().reset_index()
    fig, ax = plt.subplots()
    ax.plot(hourly['Post Hour'], hourly['Engagement Rate'], marker='o')
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Average Engagement Rate")
    ax.set_xticks(range(0, 24))
    ax.grid(True)
    st.pyplot(fig)

def plot_gender_engagement():
    st.subheader("👨‍👩‍👧 Engagement by Gender")
    gender = filtered_data.groupby('Audience Gender')['Engagement Rate'].mean().reset_index()
    fig, ax = plt.subplots()
    ax.bar(gender['Audience Gender'], gender['Engagement Rate'])
    ax.set_xlabel("Gender")
    ax.set_ylabel("Average Engagement Rate")
    st.pyplot(fig)

def plot_age_engagement():
    st.subheader("👶👵 Engagement by Age Group")
    bins = [0, 18, 25, 35, 45, 60, 100]
    labels = ['<18', '18-25', '25-35', '35-45', '45-60', '60+']
    filtered_data['Age Group'] = pd.cut(filtered_data['Audience Age'], bins=bins, labels=labels)
    age = filtered_data.groupby('Age Group')['Engagement Rate'].mean().reset_index()
    fig, ax = plt.subplots()
    ax.bar(age['Age Group'], age['Engagement Rate'])
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Average Engagement Rate")
    st.pyplot(fig)

def plot_top_hashtags():
    if 'Hashtags' in filtered_data.columns:
        st.subheader("🏷️ Top 10 Hashtags by Engagement Rate")
        hashtags = filtered_data['Hashtags'].dropna().str.split(',').explode()
        hashtag_df = filtered_data.assign(Hashtag=hashtags)
        top_tags = hashtag_df.groupby('Hashtag')['Engagement Rate'].mean().reset_index().sort_values('Engagement Rate', ascending=False).head(10)
        fig, ax = plt.subplots()
        ax.barh(top_tags['Hashtag'], top_tags['Engagement Rate'])
        ax.invert_yaxis()
        ax.set_xlabel("Average Engagement Rate")
        st.pyplot(fig)
    else:
        st.info("No ‘Hashtags’ column found in the dataset.")

# — View Handling —
if view_mode == "📁 Tabs View":
    tabs = st.tabs([
        "Engagement Decay",
        "By Hour",
        "By Gender",
        "By Age",
        "Top Hashtags"
    ])
    with tabs[0]: plot_engagement_decay()
    with tabs[1]: plot_hourly_engagement()
    with tabs[2]: plot_gender_engagement()
    with tabs[3]: plot_age_engagement()
    with tabs[4]: plot_top_hashtags()

else:
    st.title("📜 Scrollable Dashboard View")
    plot_engagement_decay()
    plot_hourly_engagement()
    plot_gender_engagement()
    plot_age_engagement()
    plot_top_hashtags()

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os

# Page configuration
st.set_page_config(page_title="Beer Tracker", page_icon="🍺", layout="wide")

# CSV file path
CSV_FILE = "beer_tracker_data.csv"

# Load data from CSV
def load_data():
    if os.path.exists(CSV_FILE):
        return pd.read_csv(CSV_FILE)
    else:
        return pd.DataFrame(columns=['Name', 'Beer Type', 'Count', 'Timestamp'])

# Save data to CSV
def save_data(df):
    df.to_csv(CSV_FILE, index=False)

# Initialize session state for storing beer data
if 'beer_data' not in st.session_state:
    st.session_state.beer_data = load_data()

# Title
st.title("🍺 Beer Consumption Tracker")

# Input section
st.header("Add Beer Consumption")
col1, col2, col3, col4 = st.columns([2, 2, 1, 1])

with col1:
    name = st.text_input("Name", placeholder="Enter your name")

with col2:
    beer_type = st.selectbox("Beer Type", options=["Omer", "Jupiler"])

with col3:
    count = st.number_input("Number of Beers", min_value=1, max_value=50, value=1)

with col4:
    st.write("")  # Spacer
    st.write("")  # Spacer
    if st.button("Add Entry", type="primary"):
        if name:
            # Normalize name: capitalize first letter, rest lowercase
            normalized_name = name.strip().capitalize()
            new_entry = pd.DataFrame({
                'Name': [normalized_name],
                'Beer Type': [beer_type],
                'Count': [count],
                'Timestamp': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            })
            st.session_state.beer_data = pd.concat([st.session_state.beer_data, new_entry], ignore_index=True)
            save_data(st.session_state.beer_data)
            st.success(f"Added {count} {beer_type}(s) for {normalized_name}!")
            st.rerun()
        else:
            st.error("Please enter a name!")

# Display section
if not st.session_state.beer_data.empty:
    st.header("📊 Statistics")
    
    # Aggregate data by name
    total_by_person = st.session_state.beer_data.groupby('Name')['Count'].sum().reset_index()
    total_by_person = total_by_person.sort_values('Count', ascending=False)
    
    # Create bar chart
    fig = px.bar(
        total_by_person,
        x='Name',
        y='Count',
        title='Total Beers Consumed by Person',
        labels={'Count': 'Number of Beers', 'Name': 'Person'},
        color='Count',
        color_continuous_scale='Oranges',
        text='Count'
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Additional statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Beers Consumed", st.session_state.beer_data['Count'].sum())
    
    with col2:
        omer_count = st.session_state.beer_data[st.session_state.beer_data['Beer Type'] == 'Omer']['Count'].sum()
        st.metric("Total Omer", int(omer_count))
    
    with col3:
        jupiler_count = st.session_state.beer_data[st.session_state.beer_data['Beer Type'] == 'Jupiler']['Count'].sum()
        st.metric("Total Jupiler", int(jupiler_count))
    
    # Two column layout for type distribution and leaderboard
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribution: Omer vs Jupiler")
        beer_by_type = st.session_state.beer_data.groupby('Beer Type')['Count'].sum().reset_index()
        
        fig2 = px.pie(
            beer_by_type,
            values='Count',
            names='Beer Type',
            color='Beer Type',
            color_discrete_map={'Omer': '#FFB366', 'Jupiler': '#FF6B6B'}
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        st.subheader("🏆 Leaderboard")
        leaderboard = total_by_person.copy()
        leaderboard['Rank'] = range(1, len(leaderboard) + 1)
        leaderboard = leaderboard[['Rank', 'Name', 'Count']]
        
        # Add medals for top 3
        if len(leaderboard) >= 1:
            leaderboard.loc[0, 'Rank'] = '🥇'
        if len(leaderboard) >= 2:
            leaderboard.loc[1, 'Rank'] = '🥈'
        if len(leaderboard) >= 3:
            leaderboard.loc[2, 'Rank'] = '🥉'
        
        st.dataframe(leaderboard, hide_index=True, use_container_width=True)
    
    # Breakdown by person and beer type
    st.subheader("Breakdown by Person and Type")
    breakdown = st.session_state.beer_data.groupby(['Name', 'Beer Type'])['Count'].sum().reset_index()
    breakdown_pivot = breakdown.pivot(index='Name', columns='Beer Type', values='Count').fillna(0)
    breakdown_pivot['Total'] = breakdown_pivot.sum(axis=1)
    breakdown_pivot = breakdown_pivot.sort_values('Total', ascending=False)
    st.dataframe(breakdown_pivot, use_container_width=True)
    
    # Recent entries
    st.header("📝 Recent Entries")
    recent_data = st.session_state.beer_data.copy()
    st.dataframe(recent_data.sort_values('Timestamp', ascending=False).head(20), hide_index=True, use_container_width=True)
    
    # Clear data button
    st.write("")
    if st.button("🗑️ Clear All Data", type="secondary"):
        st.session_state.beer_data = pd.DataFrame(columns=['Name', 'Beer Type', 'Count', 'Timestamp'])
        save_data(st.session_state.beer_data)
        st.rerun()
else:
    st.info("👆 Add some beer consumption data above to see the dashboard!")
    st.write("Start tracking Omer and Jupiler consumption!")
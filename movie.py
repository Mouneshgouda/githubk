import streamlit as st
import pandas as pd
import pickle
from difflib import get_close_matches

# Load precomputed dataset
@st.cache_data
def load_data():
    with open("movies_with_clusters.pkl", "rb") as f:
        df = pickle.load(f)
    return df

df = load_data()

# Recommendation function
def recommend(user_input, top_n=3):
    # Find closest matching title in dataset
    all_titles = df['title'].tolist()
    matches = get_close_matches(user_input, all_titles, n=1, cutoff=0.3)
    
    if matches:
        title = matches[0]
    else:
        # If no close match, pick a random movie
        title = df.sample(1)['title'].iloc[0]
    
    cluster_id = df.loc[df['title'] == title, 'cluster'].iloc[0]
    
    # Get top-rated movies from the same cluster excluding the selected movie
    sim = df.query("cluster == @cluster_id and title != @title").nlargest(top_n, 'rating')
    recommendations = [f"{r.title} (Rating: {r.rating:.2f})" for _, r in sim.iterrows()]
    
    return title, recommendations

# Streamlit UI
st.title("🎬 Movie Recommendation System")

user_input = st.text_input("Enter a movie title or any text:")

if user_input:
    selected_title, recs = recommend(user_input)
    st.subheader(f"Recommendations based on: '{selected_title}'")
    for movie in recs:
        st.write(f"• {movie}")

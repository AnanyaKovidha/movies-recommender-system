

import pickle
import streamlit as st
import requests
import pandas as pd
st.set_page_config(layout="wide")

# def fetch_poster(movie_id):
#     url = "https://api.themoviedb.org/3/movie/{}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US".format(movie_id)
#     data = requests.get(url)
#     data = data.json()
#     poster_path = data['poster_path']
#     full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
#     return full_path

import time

session = requests.Session()  # reuses one connection instead of opening 5 new ones

@st.cache_data(show_spinner=False)  # remembers posters, so the same movie isn't fetched twice
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=bf9b8cc64dbebb79e70365b460a24e9b&language=en-US"

    for attempt in range(3):
        try:
            response = session.get(url, timeout=10)
            response.raise_for_status()
            poster_path = response.json().get('poster_path')

            if poster_path:
                return "https://image.tmdb.org/t/p/w500/" + poster_path
            return None

        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt + 1} failed for movie {movie_id}: {e}")
            time.sleep(1 + attempt)  # wait 1s, then 2s, before trying again

    return None

# def fetch_poster(movie_id):
#     url = "https://api.themoviedb.org/3/movie/{}?api_key=bf9b8cc64dbebb79e70365b460a24e9b&language=en-US"
#
#     try:
#         for attempt in range(3):
#             try:
#                 data = requests.get(url.format(movie_id), timeout=30)
#                 data.raise_for_status()
#                 data = data.json()
#
#                 poster_path = data['poster_path']
#
#                 if poster_path:
#                     full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
#                     return full_path
#
#                 return None
#
#             except requests.exceptions.ConnectionError:
#                 if attempt == 2:
#                     raise
#
#     except requests.exceptions.RequestException as e:
#         print("Connection error:", e)
#         return None
#
#     except requests.exceptions.RequestException as e:
#         print("Connection error:", e)
#         return None

def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movie_names = []
    recommended_movie_posters = []
    for i in distances[1:6]:
        # fetch the movie poster
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movie_names.append(movies.iloc[i[0]].title)

    return recommended_movie_names,recommended_movie_posters


st.header('Movie Recommender System')

movies_dict = pickle.load(open('movies_dict.pkl','rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl','rb'))

movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)
if st.button('Show Recommendation'):
    names, posters = recommend(selected_movie)

    cols = st.columns(5, gap="medium")

    for idx in range(5):
        with cols[idx]:
            # Fixed-height title area so long titles don't push posters down
            st.markdown(
                f"""
                <div style="height:48px; display:flex; align-items:center;
                            justify-content:center; text-align:center;
                            font-size:14px; overflow:hidden;">
                    {names[idx]}
                </div>
                """,
                unsafe_allow_html=True
            )

            # Fixed-size poster box; object-fit keeps the image from stretching
            if posters[idx]:
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:center;">
                        <img src="{posters[idx]}"
                             style="width:150px; height:225px; object-fit:cover;
                                    border-radius:8px;">
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    """
                    <div style="width:150px; height:225px; margin:auto;
                                display:flex; align-items:center; justify-content:center;
                                background:#333; color:#aaa; border-radius:8px;
                                font-size:13px;">
                        Poster unavailable
                    </div>
                    """,
                    unsafe_allow_html=True
                )


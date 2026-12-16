# Movie Recommender System

An end-to-end, content-based movie recommendation web application powered by Natural Language Processing (NLP), FastAPI, Streamlit, and the TMDB API.

## Overview

This project recommends movies based on plot similarity and genre. It processes metadata from over 45,000 films using TF-IDF vectorization and Cosine Similarity, serves recommendations through a FastAPI backend, and displays live movie posters, ratings, and details in a clean Streamlit interface.

## Features

- **Content-Based Recommendations (TF-IDF):** Finds similar movies by analyzing combined movie overviews, genres, and taglines.
- **Genre-Based Recommendations:** Fetches popular movies from the same genre using the TMDB API.
- **Live Movie Feeds:** Browse Trending, Popular, Top Rated, Now Playing, and Upcoming movies.
- **Real-Time Search & Quick Jump:** Search movies by keyword with instant dropdown suggestions.
- **Filtering & Sorting:** Filter the home feed by minimum rating and sort by highest rated or newest releases.

## Tech Stack

- **Machine Learning & NLP:** Python 3.11, Pandas, NumPy, SciPy, Scikit-learn, NLTK
- **Backend:** FastAPI, Uvicorn, HTTPX, Pydantic
- **Frontend:** Streamlit, Requests
- **External API:** The Movie Database (TMDB) API

## Website images
<div align="center">
  <img src="Movie.png" alt="Mohd Aquib" width="100%" />
</div>
<div align="center">
  <img src="Movie2.png" alt="Mohd Aquib" width="100%" />
</div>
<div align="center">
  <img src="Movie3.png" alt="Mohd Aquib" width="100%" />
</div>
<div align="center">
  <img src="Movie4.png" alt="Mohd Aquib" width="100%" />
</div>
## Project Structure

```text
├── movies.ipynb          # Data cleaning, NLP preprocessing, TF-IDF model training & pickling
├── main.py               # FastAPI backend server and TMDB API integration
├── app.py                # Streamlit frontend application
├── requirements.txt      # Project dependencies
├── runtime.txt           # Python runtime version (3.11.9)
├── movies_metadata.csv   # Raw dataset
└── *.pkl                 # Saved model artifacts (df.pkl, indices.pkl, tfidf.pkl, tfidf_matrix.pkl)




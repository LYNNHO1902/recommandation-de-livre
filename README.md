# Book Recommendation System – NLP, Unsupervised Learning and Explainable AI

## Overview

This project implements a content-based book recommendation system using Natural Language Processing (NLP) and Machine Learning.

The system recommends books based primarily on the semantic and thematic similarity of their plot summaries rather than relying exclusively on traditional bibliographic information such as authors, ratings, or publication dates.

The main idea is to represent each book through its textual content, identify similarities between descriptions, and retrieve books sharing relevant narrative elements.

An additional focus is placed on **Explainable AI (XAI)**: the system aims not only to recommend books but also to provide insights into the textual features that contribute to each recommendation.

## Objectives

- Build a recommendation engine based on book plot summaries.
- Transform unstructured text into numerical representations.
- Explore unsupervised learning techniques for discovering thematic groups.
- Retrieve similar books using vector similarity.
- Provide interpretable explanations for recommendations.
- Deploy an interactive application using Streamlit and Docker.

## Dataset and Preprocessing

The project uses the BookSummaries dataset.

Initial dataset:
- Original records: 16,559
- Records retained after preprocessing: 13,278
- Records removed: 3,281
- Final retention rate: approximately 80.2%

The preprocessing pipeline includes:
- Text cleaning and normalization.
- Handling missing or empty plot summaries.
- Preparation of textual features.
- Construction of a consistent book catalogue.

The final catalogue contains 13,278 books.

## Text Representation – TF-IDF

Book summaries are converted into numerical vectors using **TF-IDF (Term Frequency–Inverse Document Frequency)**.

This representation gives greater importance to terms that are informative within a document while reducing the influence of terms that occur frequently throughout the entire corpus.

Vectorization configuration:
- Vocabulary size: 50,000 features
- Number of documents: 13,278
- Sparse matrix representation
- Approximately 2.33 million non-zero values

The resulting matrix is approximately 99.65% sparse.

## Dimensionality Reduction – Truncated SVD

Truncated Singular Value Decomposition (SVD) was explored to reduce the dimensionality of the TF-IDF representation.

Experiments showed:
- 100 components: approximately 6.24% explained variance.
- 200 components: approximately 9.82% explained variance.

These results highlighted the information loss associated with aggressive dimensionality reduction.

The experiments helped evaluate the trade-off between computational efficiency and the preservation of textual information.

## Unsupervised Learning Experiments

Several clustering algorithms were investigated to explore thematic structures within the book collection.

### K-Means

K-Means partitions the dataset into a predefined number of clusters by minimizing the distance between observations and their cluster centroids.

It was used to identify groups of books sharing similar narrative characteristics.

### Agglomerative Clustering

Hierarchical clustering was explored to investigate relationships between groups of books at different levels of granularity.

### DBSCAN

DBSCAN was tested as a density-based clustering method capable of identifying dense groups and detecting observations that do not belong to clearly defined clusters.

The experiments provided complementary perspectives on the thematic organization of the catalogue.

The final saved catalogue contains:
- 13,278 books.
- 30 thematic clusters.
- TF-IDF representation with 50,000 features.

## Recommendation Engine

The recommendation system uses textual similarity to retrieve books whose plot summaries are close to the query book.

The recommendation workflow includes:

1. Selecting or searching for a reference book.
2. Retrieving its textual representation.
3. Computing similarity against the catalogue.
4. Ranking candidate books by similarity.
5. Returning the most relevant recommendations.

For example, a query involving *Game of Thrones* can return related books such as *A Storm of Swords* and *A Clash of Kings*.

## Explainable AI (XAI)

An important component of this project is recommendation interpretability.

Instead of presenting similarity scores alone, the system identifies shared and influential textual terms that help explain why two books are considered similar.

For example, a comparison involving *Dracula* can highlight terms such as:
- Harker
- Dracula
- Mina
- Seward
- Van Helsing

The explanation also provides feature contribution scores to make the recommendation process more transparent.

This approach helps users understand the thematic relationships behind the recommendations.

## Application and Deployment

The application is built with **Streamlit**, providing an interactive interface for book selection and recommendation exploration.

The application is containerized with Docker to simplify execution and environment management.

## Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- TF-IDF
- Truncated SVD
- K-Means
- Agglomerative Clustering
- DBSCAN
- Cosine Similarity
- Explainable AI
- Streamlit
- Docker

## Project Structure

```text
Book-Recommendation/
├── data/
├── models/
├── notebooks/
├── app/
├── requirements.txt
├── Dockerfile
└── README.md
```

*This is an illustrative structure; refer to the actual repository for the implemented organization.*

## Future Improvements

- Experiment with sentence-transformer embeddings.
- Compare lexical TF-IDF similarity with semantic embedding-based retrieval.
- Improve recommendation explanations.
- Evaluate recommendation quality using ranking metrics.
- Introduce user preferences and hybrid recommendation strategies.
- Improve application performance for larger catalogues.


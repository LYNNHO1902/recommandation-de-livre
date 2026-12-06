
from pathlib import Path
import ast

import joblib
import numpy as np
import pandas as pd

from scipy.sparse import load_npz
from sklearn.metrics.pairwise import cosine_similarity


# Chemins du projet
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"


class BookRecommender:

    def __init__(self):
        self.books = pd.read_csv(
            DATA_DIR / "books_catalog.csv"
        ).reset_index(drop=True)

        self.vectorizer = joblib.load(
            ARTIFACTS_DIR / "tfidf_vectorizer.joblib"
        )

        self.matrix = load_npz(
            ARTIFACTS_DIR / "tfidf_matrix.npz"
        )

        # Vérification de l'alignement catalogue / matrice
        if len(self.books) != self.matrix.shape[0]:
            raise ValueError(
                "Le catalogue et la matrice TF-IDF ne sont pas alignés."
            )

        if "book_id" not in self.books.columns:
            raise ValueError("Colonne book_id absente du catalogue.")

        # Conversion des genres
        self.books["genre_list"] = (
            self.books["genre_list"].apply(self._parse_genres)
        )

        # Identifiant unique -> position dans la matrice
        self.id_to_index = {
            int(book_id): index
            for index, book_id in enumerate(self.books["book_id"])
        }

        self.feature_names = self.vectorizer.get_feature_names_out()

    @staticmethod
    def _parse_genres(value):
        if isinstance(value, list):
            return value

        if not isinstance(value, str) or not value.strip():
            return []

        try:
            result = ast.literal_eval(value)
            return result if isinstance(result, list) else []
        except (ValueError, SyntaxError):
            return []

    def search_books(self, query, limit=20):
        """Recherche de livres par titre ou auteur."""

        if not query or not query.strip():
            return self.books.iloc[0:0].copy()

        query = query.strip().casefold()

        mask = (
            self.books["title"].fillna("").str.casefold().str.contains(
                query, regex=False
            )
            |
            self.books["author"].fillna("").str.casefold().str.contains(
                query, regex=False
            )
        )

        return self.books.loc[mask].head(limit)

    def recommend(self, book_id, top_n=10):
        """Retourne les livres les plus proches par similarité cosinus."""

        book_id = int(book_id)

        if book_id not in self.id_to_index:
            raise ValueError("Livre introuvable.")

        source_idx = self.id_to_index[book_id]

        scores = cosine_similarity(
            self.matrix[source_idx],
            self.matrix
        ).flatten()

        # Exclure le livre source
        scores[source_idx] = -1

        # Classement global sur tout le catalogue
        candidate_indices = np.argsort(scores)[::-1][:top_n]

        results = self.books.iloc[candidate_indices].copy()

        results["similarity"] = scores[candidate_indices]
        results["similarity_percent"] = (
            results["similarity"] * 100
        ).round(2)

        return results.reset_index(drop=True)

    def explain(self, source_id, target_id, top_terms=8):
        """Identifie les termes TF-IDF communs aux deux livres."""

        source_idx = self.id_to_index[int(source_id)]
        target_idx = self.id_to_index[int(target_id)]

        source_vector = self.matrix[source_idx]
        target_vector = self.matrix[target_idx]

        contributions = (
            source_vector.multiply(target_vector).tocoo()
        )

        terms = pd.DataFrame({
            "term": self.feature_names[contributions.col],
            "contribution": contributions.data
        })

        terms = terms.sort_values(
            "contribution",
            ascending=False
        )

        # Éviter les doublons partiels comme "helsing"
        # et "van helsing".
        selected = []

        for _, row in terms.iterrows():
            term = row["term"]

            if any(
                term in existing or existing in term
                for existing in selected
            ):
                continue

            selected.append(term)

            if len(selected) >= top_terms:
                break

        return selected

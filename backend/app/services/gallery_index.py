"""In-memory gallery matrix and one-to-one matching (T-021).

AD-03: all reference embeddings are loaded into one float32 matrix and
searched by brute-force cosine similarity. AD-08: per Person the highest
similarity counts; faces are then assigned greedily, highest score first,
so one Person is never used for two faces in the same image (E-04).
"""

from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Person, ReferenceImage

EMBEDDING_SIZE = 512


@dataclass(frozen=True)
class MatchResult:
    """Recognition outcome for one face.

    `person_id` is None for Unknown; `similarity` is the score used for the
    match, or the best score found when the face stays Unknown.
    """

    person_id: int | None
    similarity: float | None


def _normalize(vectors: np.ndarray) -> np.ndarray:
    matrix = np.atleast_2d(vectors).astype(np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


class GalleryIndex:
    """Cosine search over all reference embeddings, cached in memory."""

    def __init__(self) -> None:
        self.invalidate()

    def invalidate(self) -> None:
        """Drop the cache; rebuild after any gallery change."""
        self._matrix = np.zeros((0, EMBEDDING_SIZE), dtype=np.float32)
        self._person_ids = np.zeros((0,), dtype=np.int64)
        self._categories: list[str] = []
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def build(
        self,
        person_ids: list[int],
        embeddings: list[np.ndarray],
        categories: list[str] | None = None,
    ) -> None:
        """Fill the cache from already-loaded rows."""
        if not embeddings:
            self.invalidate()
            self._loaded = True
            return
        self._matrix = _normalize(np.vstack(embeddings))
        self._person_ids = np.asarray(person_ids, dtype=np.int64)
        self._categories = (
            list(categories)
            if categories is not None
            else [""] * len(person_ids)
        )
        self._loaded = True

    def build_from_session(self, session: Session, model_name: str) -> None:
        """Rebuild from `reference_images`, ignoring other models (§5.4)."""
        rows = session.execute(
            select(
                ReferenceImage.person_id,
                ReferenceImage.embedding,
                Person.category,
            )
            .join(Person, Person.id == ReferenceImage.person_id)
            .where(ReferenceImage.model_name == model_name)
        ).all()
        self.build(
            [person_id for person_id, _, _ in rows],
            [
                np.frombuffer(embedding, dtype=np.float32)
                for _, embedding, _ in rows
            ],
            [category for _, _, category in rows],
        )

    def match(
        self,
        embeddings: list[np.ndarray],
        threshold: float,
        category: str | None = None,
    ) -> list[MatchResult]:
        """Label each face with at most one Person each, greedily (E-04).

        With `category`, only references of persons in that category are
        considered (AD-26); everyone else stays Unknown.
        """
        if not embeddings:
            return []
        if self._matrix.shape[0] == 0:
            return [MatchResult(None, None) for _ in embeddings]

        queries = _normalize(np.vstack(embeddings))
        if category is None:
            matrix = self._matrix
            reference_person_ids = self._person_ids
        else:
            keep = np.asarray(
                [item == category for item in self._categories],
                dtype=bool,
            )
            if not keep.any():
                return [MatchResult(None, None) for _ in embeddings]
            matrix = self._matrix[keep]
            reference_person_ids = self._person_ids[keep]

        similarities = queries @ matrix.T

        person_ids = np.unique(reference_person_ids)
        person_of_reference = np.searchsorted(
            person_ids, reference_person_ids
        )
        person_scores = np.full(
            (queries.shape[0], len(person_ids)), -np.inf, dtype=np.float32
        )
        for position in range(len(person_ids)):
            columns = person_of_reference == position
            person_scores[:, position] = similarities[:, columns].max(axis=1)

        assignments: dict[int, MatchResult] = {}
        taken: set[int] = set()
        face_order = np.argsort(-person_scores.max(axis=1), kind="stable")
        for face_index in face_order:
            scores = person_scores[face_index]
            assignment = MatchResult(None, float(scores.max()))
            for position in np.argsort(-scores, kind="stable"):
                score = float(scores[position])
                if score < threshold:
                    break
                if position in taken:
                    continue
                taken.add(position)
                assignment = MatchResult(int(person_ids[position]), score)
                break
            assignments[int(face_index)] = assignment
        return [assignments[i] for i in range(len(embeddings))]

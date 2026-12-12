"""Tests for `app.services.gallery_index` (T-021; AD-08, E-04)."""

import numpy as np
import pytest
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import make_engine
from app.models import Person, ReferenceImage
from app.services.gallery_index import GalleryIndex


def embedding(*values: float) -> np.ndarray:
    vector = np.zeros(512, dtype=np.float32)
    vector[: len(values)] = values
    return vector


def build_index(*persons: list[float]) -> GalleryIndex:
    index = GalleryIndex()
    embeddings = [embedding(*person) for person in persons]
    index.build(list(range(1, len(persons) + 1)), embeddings)
    return index


def test_empty_gallery_returns_unknowns():
    index = build_index()

    [result] = index.match([embedding(1.0)], 0.45)

    assert result.person_id is None
    assert result.similarity is None


def test_unloaded_index_returns_unknowns():
    [result] = GalleryIndex().match([embedding(1.0)], 0.45)

    assert result.person_id is None
    assert result.similarity is None


def test_single_match_above_threshold():
    index = build_index([1.0])

    [result] = index.match([embedding(1.0)], 0.45)

    assert result.person_id == 1
    assert result.similarity == pytest.approx(1.0)


def test_match_exactly_at_threshold_is_accepted():
    index = build_index([0.6, 0.8])

    [result] = index.match([embedding(1.0)], 0.6)

    assert result.person_id == 1
    assert result.similarity == pytest.approx(0.6)


def test_below_threshold_is_unknown_but_keeps_the_score():
    index = build_index([1.0])

    [result] = index.match([embedding(0.5, 0.8660254)], 0.6)

    assert result.person_id is None
    assert result.similarity == pytest.approx(0.5, abs=1e-6)


def test_second_face_falls_back_to_the_next_best_person():
    index = build_index([1.0], [0.0, 1.0])

    results = index.match([embedding(1.0), embedding(0.8, 0.6)], 0.45)

    assert results[0].person_id == 1
    assert results[0].similarity == pytest.approx(1.0)
    assert results[1].person_id == 2
    assert results[1].similarity == pytest.approx(0.6)


def test_competing_face_becomes_unknown_when_no_person_is_free():
    index = build_index([1.0])

    results = index.match([embedding(1.0), embedding(0.9, 0.4358899)], 0.45)

    assert results[0].person_id == 1
    assert results[1].person_id is None
    assert results[1].similarity == pytest.approx(0.9, abs=1e-6)


def test_invalidate_clears_the_cache():
    index = build_index([1.0])

    index.invalidate()

    assert index.is_loaded is False
    [result] = index.match([embedding(1.0)], 0.45)
    assert result.person_id is None


def test_category_scope_restricts_matching():
    index = GalleryIndex()
    index.build(
        [1, 2],
        [embedding(1.0), embedding(1.0)],
        ["artist", "football_player"],
    )

    [unscoped] = index.match([embedding(1.0)], 0.45)
    [scoped] = index.match([embedding(1.0)], 0.45, "football_player")

    assert unscoped.person_id == 1
    assert scoped.person_id == 2
    assert scoped.similarity == pytest.approx(1.0)


def test_category_scope_without_references_is_unknown():
    index = GalleryIndex()
    index.build([1], [embedding(1.0)], ["artist"])

    [result] = index.match([embedding(1.0)], 0.45, "other")

    assert result.person_id is None
    assert result.similarity is None


def test_build_from_session_loads_categories(tmp_path):
    engine = make_engine(tmp_path / "scope.db")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as session:
            for name, category, vector in (
                ("Ada", "artist", embedding(1.0)),
                ("Bea", "football_player", embedding(1.0)),
            ):
                person = Person(name=name, category=category)
                person.references.append(
                    ReferenceImage(
                        file_path=f"references/{name}.jpg",
                        thumb_path=f"thumbs/r_{name}.jpg",
                        embedding=vector.tobytes(),
                        det_score=0.9,
                        model_name="fake",
                    )
                )
                session.add(person)
            session.commit()

            index = GalleryIndex()
            index.build_from_session(session, "fake")

            [scoped] = index.match(
                [embedding(1.0)], 0.45, "football_player"
            )

        assert scoped.person_id == 2
    finally:
        engine.dispose()


def test_build_from_session_ignores_other_models(tmp_path):
    engine = make_engine(tmp_path / "gallery.db")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as session:
            person = Person(name="Ada", category="artist")
            person.references.append(
                ReferenceImage(
                    file_path="references/1/a.jpg",
                    thumb_path="thumbs/r_a.jpg",
                    embedding=embedding(1.0).tobytes(),
                    det_score=0.9,
                    model_name="buffalo_s",
                )
            )
            person.references.append(
                ReferenceImage(
                    file_path="references/1/b.jpg",
                    thumb_path="thumbs/r_b.jpg",
                    embedding=embedding(0.0, 1.0).tobytes(),
                    det_score=0.9,
                    model_name="other_model",
                )
            )
            session.add(person)
            session.commit()
            person_id = person.id

            index = GalleryIndex()
            index.build_from_session(session, "buffalo_s")

            assert index.is_loaded is True
            [same_model] = index.match([embedding(1.0)], 0.45)
            [other_model] = index.match([embedding(0.0, 1.0)], 0.45)

        assert same_model.person_id == person_id
        assert other_model.person_id is None
    finally:
        engine.dispose()

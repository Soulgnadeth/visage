"""Tests for the SQLAlchemy models (T-014; architecture §5)."""

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.db.session import make_engine
from app.models import Analysis, Face, Person, ReferenceImage


@pytest.fixture
def db(tmp_path):
    engine = make_engine(tmp_path / "models.db")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


def add_sample(session: Session):
    person = Person(name="Ada Lovelace", category="artist")
    reference = ReferenceImage(
        person=person,
        file_path="references/1/a.jpg",
        thumb_path="thumbs/r_a.jpg",
        embedding=b"\x00" * 2048,
        det_score=0.91,
        model_name="buffalo_s",
    )
    analysis = Analysis(
        image_path="uploads/a.jpg",
        thumb_path="thumbs/a_a.jpg",
        original_filename="a.jpg",
        width=4032,
        height=3024,
        face_count=1,
        model_name="buffalo_s",
        threshold_used=0.45,
        inference_ms=12,
    )
    face = Face(
        analysis=analysis,
        idx=0,
        bbox_x=10,
        bbox_y=20,
        bbox_w=80,
        bbox_h=80,
        det_score=0.93,
        embedding=b"\x00" * 2048,
        person=person,
        similarity=0.73,
        label_status="auto_matched",
    )
    session.add_all([person, analysis])
    session.commit()
    return person, reference, analysis, face


def test_all_tables_are_created(db):
    tables = set(inspect(db.get_bind()).get_table_names())
    assert {
        "persons",
        "reference_images",
        "analyses",
        "faces",
        "settings",
        "video_analyses",
        "video_people",
        "video_frames",
        "video_boxes",
    } <= tables


def test_deleting_person_cascades_references_and_nulls_faces(db):
    person, reference, analysis, face = add_sample(db)
    person_id, reference_id = person.id, reference.id
    face_id, analysis_id = face.id, analysis.id

    db.delete(person)
    db.commit()

    assert db.get(Person, person_id) is None
    assert db.get(ReferenceImage, reference_id) is None
    surviving_face = db.get(Face, face_id)
    assert surviving_face is not None
    assert surviving_face.person_id is None
    assert surviving_face.analysis_id == analysis_id


def test_deleting_analysis_cascades_faces(db):
    _, _, analysis, face = add_sample(db)
    face_id = face.id

    db.delete(analysis)
    db.commit()

    assert db.get(Face, face_id) is None


def test_person_names_are_case_insensitively_unique(db):
    db.add(Person(name="Grace Hopper", category="other"))
    db.commit()

    db.add(Person(name="grace hopper", category="artist"))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_category_is_free_text_at_the_database_level(db):
    """Phase 21: the DB no longer restricts categories (the service does)."""
    person = Person(name="Singer", category="singer")
    db.add(person)
    db.commit()

    assert db.get(Person, person.id).category == "singer"


def test_invalid_label_status_is_rejected(db):
    analysis = Analysis(
        image_path="uploads/b.jpg",
        thumb_path="thumbs/a_b.jpg",
        original_filename="b.jpg",
        width=100,
        height=100,
        face_count=1,
        model_name="buffalo_s",
        threshold_used=0.45,
        inference_ms=5,
    )
    face = Face(
        analysis=analysis,
        idx=0,
        bbox_x=0,
        bbox_y=0,
        bbox_w=10,
        bbox_h=10,
        det_score=0.9,
        embedding=b"\x00" * 2048,
        label_status="bogus",
    )
    db.add(face)

    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

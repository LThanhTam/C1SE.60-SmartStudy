import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

from app.initial_data import _ensure_attempt_answer_unique_index


def test_existing_quiz_attempt_answers_get_unique_index():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE quiz_attempt_answers ("
            "id INTEGER PRIMARY KEY, attempt_id VARCHAR(36), question_id INTEGER)"
        ))

    _ensure_attempt_answer_unique_index(engine)

    with engine.begin() as connection:
        connection.execute(text(
            "INSERT INTO quiz_attempt_answers (attempt_id, question_id) VALUES ('attempt-1', 7)"
        ))
        with pytest.raises(IntegrityError):
            connection.execute(text(
                "INSERT INTO quiz_attempt_answers (attempt_id, question_id) VALUES ('attempt-1', 7)"
            ))

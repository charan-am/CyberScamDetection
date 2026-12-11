"""Unit tests for the Cyber Academy content and grading."""

from __future__ import annotations

import pytest

from scamdetector import academy


@pytest.mark.unit
def test_beginner_mode_is_a_subset_of_senior_mode():
    beginner = academy.lessons_for("Beginner")
    senior = academy.lessons_for("Senior")
    assert beginner
    assert set(lesson.id for lesson in beginner) <= set(lesson.id for lesson in senior)
    assert len(senior) > len(beginner)


@pytest.mark.unit
def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError):
        academy.lessons_for("Expert")


@pytest.mark.unit
def test_lesson_ids_are_unique_and_have_quiz_and_exercise():
    ids = [lesson.id for lesson in academy.LESSONS]
    assert len(ids) == len(set(ids))
    for lesson in academy.LESSONS:
        assert lesson.quiz
        assert lesson.exercise
        assert lesson.sections
        assert lesson.minutes > 0


@pytest.mark.unit
def test_grading_all_correct_passes():
    lesson = academy.get_lesson("phishing-basics")
    answers = {question.id: question.correct_index for question in lesson.quiz}
    result = academy.grade_quiz(lesson.id, answers)
    assert result.score == len(lesson.quiz)
    assert result.percent == 100.0
    assert result.passed is True


@pytest.mark.unit
def test_grading_empty_answers_fails_without_crashing():
    result = academy.grade_quiz("phishing-basics", {})
    assert result.score == 0
    assert result.percent == 0.0
    assert result.passed is False
    assert all(item.chosen is None for item in result.results)


@pytest.mark.unit
def test_out_of_range_answers_are_treated_as_unanswered():
    lesson = academy.get_lesson("otp-upi")
    question = lesson.quiz[0]
    result = academy.grade_quiz(lesson.id, {question.id: 99})
    first = next(item for item in result.results if item.question_id == question.id)
    assert first.chosen is None


@pytest.mark.unit
def test_unknown_lesson_is_rejected():
    with pytest.raises(ValueError):
        academy.grade_quiz("does-not-exist", {})


@pytest.mark.unit
def test_exercise_evaluation_marks_correct_and_incorrect():
    exercise = academy.get_exercise("phishing-ex1")
    correct = next(option for option in exercise.options if option.correct)
    wrong = next(option for option in exercise.options if not option.correct)

    good = academy.evaluate_exercise(exercise.id, correct.id)
    bad = academy.evaluate_exercise(exercise.id, wrong.id)
    assert good.correct is True
    assert bad.correct is False
    assert good.explanation and bad.explanation


@pytest.mark.unit
def test_unknown_exercise_choice_is_rejected():
    with pytest.raises(ValueError):
        academy.evaluate_exercise("phishing-ex1", "zzz")


@pytest.mark.unit
def test_progress_summary_counts_only_known_lessons():
    summary = academy.progress_summary({"phishing-basics", "unknown"}, {"phishing-basics": 100.0})
    assert summary.completed == 1
    assert summary.total == len(academy.LESSONS)
    assert summary.average_percent == 100.0
    assert summary.next_lesson


@pytest.mark.unit
def test_no_lesson_asks_for_a_real_credential():
    forbidden = ("enter your real", "send your real", "provide your real")
    corpus = " ".join(
        section.body.lower()
        for lesson in academy.LESSONS
        for section in lesson.sections
    )
    assert not any(phrase in corpus for phrase in forbidden)

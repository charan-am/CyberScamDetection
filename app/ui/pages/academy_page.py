"""Cyber Academy page: lessons, quizzes, scam-spotting exercises and progress."""

from __future__ import annotations

import streamlit as st

from scamdetector import academy

from .. import components as c, v3components as v3


def _mode_changed() -> None:
    mode = st.session_state.academy_mode
    available = academy.lessons_for(mode)
    st.session_state.academy_lesson = available[0].id
    st.session_state.pop("academy_exercise_result", None)


def _lesson_changed() -> None:
    st.session_state.pop("academy_exercise_result", None)


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "AI CyberGuardian · Cyber Academy",
            "Learn the pattern, then prove you can spot it",
            "Short lessons, multiple-choice checks and identify-the-scam exercises. "
            "Beginner mode covers the essentials; Senior mode adds impersonation, "
            "sextortion and post-fraud response.",
        ),
        unsafe_allow_html=True,
    )

    if "academy_mode" not in st.session_state:
        st.session_state.academy_mode = "Beginner"
    if "academy_lesson" not in st.session_state:
        st.session_state.academy_lesson = academy.lessons_for("Beginner")[0].id
    if "academy_completed" not in st.session_state:
        st.session_state.academy_completed = []
    if "academy_scores" not in st.session_state:
        st.session_state.academy_scores = {}
    if "academy_quiz_results" not in st.session_state:
        st.session_state.academy_quiz_results = {}

    mode = st.radio(
        "Learning mode",
        academy.MODES,
        key="academy_mode",
        horizontal=True,
        on_change=_mode_changed,
    )
    lessons = academy.lessons_for(mode)
    by_id = {lesson.id: lesson for lesson in lessons}
    if st.session_state.academy_lesson not in by_id:
        st.session_state.academy_lesson = lessons[0].id

    lesson_id = st.selectbox(
        "Lesson",
        list(by_id),
        key="academy_lesson",
        format_func=lambda value: by_id[value].title,
        on_change=_lesson_changed,
    )
    lesson = by_id[lesson_id]

    progress = academy.progress_summary(
        st.session_state.academy_completed,
        st.session_state.academy_scores,
    )
    st.markdown(v3.progress_panel(progress, st.session_state.academy_completed), unsafe_allow_html=True)

    st.markdown(v3.lesson_card(lesson), unsafe_allow_html=True)

    st.markdown(
        c.section_header(
            "Knowledge check",
            "Three questions, immediate explanations",
            "Answers are graded in memory for this session. This is not a certification.",
        ),
        unsafe_allow_html=True,
    )
    with st.form(key=f"quiz-{lesson.id}"):
        choices: dict[str, int] = {}
        for number, question in enumerate(lesson.quiz, start=1):
            st.markdown(f"**{number}. {question.prompt}**")
            choice = st.radio(
                "Choose one",
                options=list(range(len(question.options))),
                format_func=lambda index, question=question: question.options[index],
                key=f"quiz-{lesson.id}-{question.id}",
                label_visibility="collapsed",
                index=None,
            )
            if choice is not None:
                choices[question.id] = int(choice)
        submitted = st.form_submit_button("Submit answers", type="primary", width="stretch")

    if submitted:
        result = academy.grade_quiz(lesson.id, choices)
        st.session_state.academy_quiz_results[lesson.id] = result
        st.session_state.academy_scores[lesson.id] = result.percent
        if result.passed:
            completed = list(st.session_state.academy_completed)
            if lesson.id not in completed:
                completed.append(lesson.id)
            st.session_state.academy_completed = completed

    quiz_result = st.session_state.academy_quiz_results.get(lesson.id)
    if quiz_result is not None:
        st.markdown(v3.quiz_result_panel(quiz_result), unsafe_allow_html=True)

    st.markdown(
        c.section_header(
            "Identify the scam",
            "Apply the pattern to a fresh scenario",
            "These scenarios are fictional and inert. No real link, account or credential is used.",
        ),
        unsafe_allow_html=True,
    )
    exercise = lesson.exercise
    st.markdown(
        f'<div class="cs-v3-scenario"><div class="cs-subhead">Scenario</div>'
        f'<p>{c.esc(exercise.scenario)}</p></div>',
        unsafe_allow_html=True,
    )
    with st.form(key=f"exercise-{exercise.id}"):
        option = st.radio(
            exercise.prompt,
            options=[item.id for item in exercise.options],
            format_func=lambda value, exercise=exercise: next(
                item.text for item in exercise.options if item.id == value
            ),
            key=f"exercise-{exercise.id}-choice",
            index=None,
            label_visibility="collapsed",
        )
        checked = st.form_submit_button("Check my answer", width="stretch")
    if checked:
        if option is None:
            st.warning("Choose one option first.", icon="✏️")
        else:
            st.session_state.academy_exercise_result = academy.evaluate_exercise(exercise.id, option)
    exercise_result = st.session_state.get("academy_exercise_result")
    if exercise_result is not None and exercise_result.exercise_id == exercise.id:
        tone = "good" if exercise_result.correct else "danger"
        st.markdown(
            f'<div class="cs-v3-exercise cs-v3-{tone}">'
            f'<div class="cs-v3-overview-head">'
            f'<span class="cs-v3-badge cs-v3-{tone}">'
            f'{"Correct" if exercise_result.correct else "Not quite"}</span></div>'
            f"<p>{c.esc(exercise_result.explanation)}</p>"
            f'<div class="cs-v3-small">{c.esc(exercise_result.takeaway)}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        c.callout(
            "No credential collection",
            "The Academy never asks for a password, OTP, card number or real account. "
            "If any training page asks for one, it is not part of this project.",
            "warn",
        ),
        unsafe_allow_html=True,
    )

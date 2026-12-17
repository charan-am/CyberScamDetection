"""Cyber Academy: lessons, multiple-choice quizzes and scam-spotting exercises.

All scenarios are fictional and inert. The module never collects credentials,
never sends mail and never runs a phishing page. Progress is computed from
values supplied by the caller; the library stores nothing.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "QuizQuestion",
    "ScamOption",
    "ScamExercise",
    "LessonSection",
    "Lesson",
    "QuizResult",
    "ExerciseResult",
    "ProgressSummary",
    "MODES",
    "lessons_for",
    "get_lesson",
    "get_exercise",
    "grade_quiz",
    "evaluate_exercise",
    "progress_summary",
]

MODES = ("Beginner", "Senior")


@dataclass(frozen=True)
class QuizQuestion:
    id: str
    prompt: str
    options: tuple[str, ...]
    correct_index: int
    explanation: str


@dataclass(frozen=True)
class ScamOption:
    id: str
    text: str
    correct: bool
    explanation: str


@dataclass(frozen=True)
class ScamExercise:
    id: str
    prompt: str
    scenario: str
    options: tuple[ScamOption, ...]
    takeaway: str


@dataclass(frozen=True)
class LessonSection:
    heading: str
    body: str


@dataclass(frozen=True)
class Lesson:
    id: str
    mode: str
    title: str
    eyebrow: str
    summary: str
    minutes: int
    sections: tuple[LessonSection, ...]
    quiz: tuple[QuizQuestion, ...]
    exercise: ScamExercise


@dataclass(frozen=True)
class QuestionResult:
    question_id: str
    chosen: int | None
    correct_index: int
    correct: bool
    explanation: str


@dataclass(frozen=True)
class QuizResult:
    lesson_id: str
    score: int
    total: int
    percent: float
    passed: bool
    results: tuple[QuestionResult, ...]
    note: str = ""


@dataclass(frozen=True)
class ExerciseResult:
    exercise_id: str
    choice_id: str
    correct: bool
    explanation: str
    takeaway: str


@dataclass(frozen=True)
class ProgressSummary:
    completed: int
    total: int
    average_percent: float | None
    next_lesson: str | None
    note: str


def _lesson(
    lesson_id: str,
    mode: str,
    title: str,
    eyebrow: str,
    summary: str,
    minutes: int,
    sections: tuple[tuple[str, str], ...],
    quiz: tuple[QuizQuestion, ...],
    exercise: ScamExercise,
) -> Lesson:
    return Lesson(
        id=lesson_id,
        mode=mode,
        title=title,
        eyebrow=eyebrow,
        summary=summary,
        minutes=minutes,
        sections=tuple(LessonSection(*section) for section in sections),
        quiz=quiz,
        exercise=exercise,
    )


LESSONS: tuple[Lesson, ...] = (
    _lesson(
        "phishing-basics",
        "Beginner",
        "Spot a phishing link before you click",
        "Academy · Lesson 1",
        "Learn how fake login pages imitate real brands, and how to read a domain safely.",
        8,
        (
            (
                "What phishing is",
                "A phishing message pretends to be from a bank, courier, government office or employer. It wants you to open a link, call a number or install an app. The goal is your password, OTP, card details or a payment.",
            ),
            (
                "Read the real domain",
                "The part immediately before .com, .in, .org or another suffix is the registered domain. In secure-sbi-login.example, the registered domain is example — not sbi. Text before the real domain is a subdomain chosen by the attacker.",
            ),
            (
                "HTTPS is not trust",
                "A padlock means the connection is encrypted. It does not mean the site is genuine. Scam sites can obtain certificates too. Check the domain and open the official app instead.",
            ),
            (
                "What to do",
                "Do not click. Open the organisation's official app or type its known address yourself. Never enter an OTP, PIN, CVV or password after following a link in a message.",
            ),
        ),
        (
            QuizQuestion(
                "phishing-q1",
                "Which is the registered domain in https://sbi-kyc-verify.example/login?",
                ("sbi-kyc-verify.example", "example", "sbi", "login"),
                1,
                "The registered domain is the label immediately before the public suffix: example. The rest is a subdomain chosen to look like SBI.",
            ),
            QuizQuestion(
                "phishing-q2",
                "A site shows a padlock and https://. What does that prove?",
                ("The site is genuine", "The connection is encrypted", "The bank owns the site", "The page is safe to enter an OTP"),
                1,
                "HTTPS encrypts the connection. It does not verify who owns the site or make it safe.",
            ),
            QuizQuestion(
                "phishing-q3",
                "You receive an SMS saying your KYC will expire today. What is the safest first step?",
                ("Click the link quickly", "Reply with your Aadhaar number", "Open your bank's official app or visit a branch", "Forward it to a friend to check"),
                2,
                "Use an official channel you already trust. A deadline in the message is pressure, not proof.",
            ),
        ),
        ScamExercise(
            "phishing-ex1",
            "Which message is the phishing attempt?",
            "Three messages arrive. Only one is trying to move you to a fake login page.",
            (
                ScamOption(
                    "a",
                    "Your parcel is delayed. Track it in the official courier app using your existing order number.",
                    False,
                    "This message asks you to use a channel you already have and gives no link. It is the safer pattern.",
                ),
                ScamOption(
                    "b",
                    "URGENT: your SBI account will be blocked today. Verify at http://sbi-verify.example/login within 2 hours.",
                    True,
                    "Urgency, a threat, a lookalike subdomain and a login link are classic phishing signs. The registered domain is example, not SBI.",
                ),
                ScamOption(
                    "c",
                    "Your electricity bill is ready in the official app. No payment link is included.",
                    False,
                    "No link, no urgent demand and a pointer to an app you control. That is the safer pattern.",
                ),
            ),
            "Phishing needs you to act inside the attacker's page. Opening the official app breaks the chain.",
        ),
    ),
    _lesson(
        "otp-upi",
        "Beginner",
        "OTP, UPI and the request that takes money out",
        "Academy · Lesson 2",
        "Understand why an OTP is never shared and why approving a collect request is a payment, not a refund.",
        9,
        (
            (
                "An OTP is a key, not a password",
                "A one-time password proves that whoever enters it controls your phone. If you read it to someone, you lend them that control. No genuine support agent needs it.",
            ),
            (
                "Collect requests take money",
                "A UPI collect request asks you to approve a debit. Approving it can move money out of your account. Receiving money never requires you to scan a QR code, approve a request or enter your PIN.",
            ),
            (
                "QR codes hide the payee",
                "A QR code is just data. The payee name shown by your app is self-declared. Check the name and UPI ID in your own app before paying, and never scan a QR sent by a stranger to 'receive' a refund.",
            ),
            (
                "If it already happened",
                "Call 1930 immediately, inform your bank, freeze the card or account if needed, and file a complaint at cybercrime.gov.in. Speed matters more than a perfect explanation.",
            ),
        ),
        (
            QuizQuestion(
                "otp-q1",
                "A caller says they are from your bank and asks for the OTP to reverse a wrong transfer. What do you do?",
                ("Read the OTP to them", "Share only the first four digits", "Hang up and call the number on your card", "Send the OTP by SMS"),
                2,
                "No genuine bank asks for an OTP. End the call and use a number you already trust.",
            ),
            QuizQuestion(
                "otp-q2",
                "You are selling an item online. The buyer sends a UPI collect request so you can 'receive' the money. What happens if you approve it?",
                ("You receive money", "Money may leave your account", "Nothing happens", "The buyer's account is frozen"),
                1,
                "A collect request is a debit request. Approving it can take money out. Receiving money does not need approval.",
            ),
            QuizQuestion(
                "otp-q3",
                "Which action is safe after money was debited by a fraudster?",
                ("Wait for the bank to call you", "Call 1930 and inform your bank now", "Pay a recovery agent", "Share the transaction OTP with support"),
                1,
                "Report immediately through official channels. Recovery agents who demand an upfront fee are a second scam.",
            ),
        ),
        ScamExercise(
            "otp-ex1",
            "What is the safest response?",
            "A WhatsApp message says: 'I sent you Rs 5,000 by mistake. Please approve this collect request to return it.'",
            (
                ScamOption(
                    "a",
                    "Approve the request because the sender made a mistake",
                    False,
                    "Approving can debit your account. The story does not change what the request does.",
                ),
                ScamOption(
                    "b",
                    "Send the money back with a fresh UPI transfer",
                    False,
                    "Never send money based on an unverified story. Check your own bank statement first.",
                ),
                ScamOption(
                    "c",
                    "Do not approve anything; check your bank statement and report the request",
                    True,
                    "You control the approval. Verify with your bank, not with the sender, and report the request.",
                ),
            ),
            "A collect request is a debit request. Your approval is the payment.",
        ),
    ),
    _lesson(
        "jobs-investment",
        "Beginner",
        "Fake jobs, task schemes and guaranteed returns",
        "Academy · Lesson 3",
        "Recognise advance-fee job fraud, task scams and investment schemes that invent profits.",
        9,
        (
            (
                "Real jobs do not charge you",
                "A genuine employer pays you. Registration, training, deposit and equipment fees are warning signs, especially when the process starts in a messaging app.",
            ),
            (
                "Small payouts build trust",
                "Task scams often pay a small amount first. Then a larger 'deposit' is needed to unlock more work. The withdrawal is blocked and more fees appear.",
            ),
            (
                "Guaranteed returns are impossible",
                "Markets carry risk. Anyone promising a fixed high return, a 'sure shot' or doubled money is selling a story, not an investment.",
            ),
            (
                "Verify the entity",
                "Check the company's official careers page, registered address and regulator registration. Do not rely on a screenshot of a certificate sent by the recruiter.",
            ),
        ),
        (
            QuizQuestion(
                "job-q1",
                "A work-from-home job asks for a Rs 2,000 registration fee before your first task. What is the best conclusion?",
                ("Normal onboarding cost", "A strong warning sign of job fraud", "Proof that the job is real", "Fine if they refund it later"),
                1,
                "Legitimate employers do not require candidates to pay to work.",
            ),
            QuizQuestion(
                "job-q2",
                "A trading group shows screenshots of huge profits and asks you to deposit more to unlock withdrawals. What is happening?",
                ("A normal brokerage process", "A likely fake-investment scheme", "A tax requirement", "A bank verification"),
                1,
                "Blocked withdrawals followed by demands for more money are a classic fake-investment pattern.",
            ),
            QuizQuestion(
                "job-q3",
                "Where should you verify an investment platform?",
                ("The Telegram group's admin", "A screenshot sent by the seller", "The relevant official regulator's register", "The app's five-star reviews"),
                2,
                "Verify registration through the official regulator, not through material supplied by the seller.",
            ),
        ),
        ScamExercise(
            "job-ex1",
            "Which offer deserves the most suspicion?",
            "You receive three work-from-home offers.",
            (
                ScamOption(
                    "a",
                    "A company interviews you through its official careers portal and pays a salary.",
                    False,
                    "An official portal, an interview and no fee is the normal pattern.",
                ),
                ScamOption(
                    "b",
                    "A Telegram recruiter offers Rs 3,000 per day for liking videos, but you must deposit Rs 5,000 to unlock tasks.",
                    True,
                    "A deposit to unlock work is the core of a task scam. The daily earning figure is bait.",
                ),
                ScamOption(
                    "c",
                    "A local shop asks you to visit in person for a part-time role.",
                    False,
                    "A verifiable local employer with no upfront fee is the safer pattern.",
                ),
            ),
            "If you must pay to work or deposit to withdraw, stop.",
        ),
    ),
    _lesson(
        "digital-arrest",
        "Senior",
        "Digital arrest, impersonation and coercive calls",
        "Academy · Lesson 4",
        "Understand the psychology of law-enforcement impersonation and how to break the isolation.",
        10,
        (
            (
                "There is no digital arrest",
                "Indian police do not arrest people over a video call, demand money into a government account or order secrecy from family. Impersonators use a fake uniform, a script and a fabricated notice.",
            ),
            (
                "The script uses fear and isolation",
                "The caller claims a parcel contains narcotics or that your Aadhaar is linked to money laundering. They keep you on the call so you cannot check with anyone. Isolation is the mechanism.",
            ),
            (
                "Break the call",
                "Disconnect. Do not send money, share bank details or install a screen-sharing app. Verify any notice through the named agency's official website or a local police station.",
            ),
            (
                "Report",
                "Call 1930 and file a complaint at cybercrime.gov.in. If you transferred money, tell your bank immediately and preserve the call records.",
            ),
        ),
        (
            QuizQuestion(
                "arrest-q1",
                "A video caller in uniform says a parcel in your name contained narcotics and you must pay a 'verification deposit'. What is this?",
                ("A real police procedure", "A digital-arrest impersonation scam", "A customs refund", "A court fee"),
                1,
                "Real agencies do not collect money over a video call. This is a recognised impersonation pattern.",
            ),
            QuizQuestion(
                "arrest-q2",
                "Why does the caller tell you not to speak to your family?",
                ("To protect an investigation", "To isolate you from people who would spot the scam", "Because of privacy law", "To schedule a court date"),
                1,
                "Isolation prevents a second opinion. Breaking it is a key defence.",
            ),
            QuizQuestion(
                "arrest-q3",
                "What should you do first?",
                ("Pay to avoid arrest", "Install the app they send", "Disconnect and verify through an official channel", "Share your Aadhaar to prove identity"),
                2,
                "Disconnect, then verify independently. Never pay or share identity documents under pressure.",
            ),
        ),
        ScamExercise(
            "arrest-ex1",
            "Which response is safest?",
            "A caller claims to be from CBI, says your Aadhaar is linked to a money-laundering case, and demands Rs 2 lakh to 'settle' the case on a video call.",
            (
                ScamOption(
                    "a",
                    "Stay on the call and negotiate the amount",
                    False,
                    "Staying on the call sustains the coercion. There is no legitimate settlement to negotiate.",
                ),
                ScamOption(
                    "b",
                    "Disconnect, tell someone you trust, and verify with the official agency or local police",
                    True,
                    "Breaking isolation and using an independent channel defeats the impersonation.",
                ),
                ScamOption(
                    "c",
                    "Send a smaller amount to show good faith",
                    False,
                    "Any payment rewards the fraud and may increase demands.",
                ),
            ),
            "Fear plus urgency plus secrecy is the signature. Disconnect and verify.",
        ),
    ),
    _lesson(
        "social-media",
        "Senior",
        "Sextortion, romance fraud and private-image threats",
        "Academy · Lesson 5",
        "Respond safely to blackmail and understand why paying never ends the demands.",
        10,
        (
            (
                "Do not pay",
                "Paying a blackmailer usually increases demands. It also confirms that you are responsive. Stop the conversation and preserve evidence.",
            ),
            (
                "Preserve, do not spread",
                "Save the profile URL, messages, payment details and timestamps. Do not forward the private image. Report the account to the platform.",
            ),
            (
                "Romance and investment overlap",
                "A long online relationship that turns into an investment request is often a 'pig-butchering' scheme. The relationship is the delivery mechanism for the fraud.",
            ),
            (
                "Get support",
                "Report at cybercrime.gov.in or call 1930. Tell someone you trust. Being targeted is not your fault, and you do not have to handle it alone.",
            ),
        ),
        (
            QuizQuestion(
                "social-q1",
                "A stranger threatens to share a private video unless you pay. What is the best first action?",
                ("Pay once to make it stop", "Send more images to negotiate", "Stop responding, preserve evidence and report", "Delete all messages"),
                2,
                "Paying tends to increase demands. Preserve evidence and use official reporting channels.",
            ),
            QuizQuestion(
                "social-q2",
                "An online partner you have never met asks you to invest in their family's trading platform. What is the likely pattern?",
                ("A genuine relationship milestone", "Romance-enabled investment fraud", "A normal banking request", "A currency exchange"),
                1,
                "Long-distance romance followed by an investment request is a known fraud pattern.",
            ),
            QuizQuestion(
                "social-q3",
                "Which detail is most useful to preserve for a complaint?",
                ("The private image itself, forwarded to friends", "Profile URL, messages and payment references", "Only a screenshot of the profile photo", "The blackmailer's demands, deleted"),
                1,
                "A complaint needs identifiers and a timeline, not wider distribution of private material.",
            ),
        ),
        ScamExercise(
            "social-ex1",
            "What should you do?",
            "An Instagram account threatens to publish a private chat unless you send Rs 20,000 in crypto.",
            (
                ScamOption(
                    "a",
                    "Pay in crypto to end it quietly",
                    False,
                    "Payment often leads to further demands and cannot guarantee deletion.",
                ),
                ScamOption(
                    "b",
                    "Stop responding, save evidence, report the account, and contact 1930/cybercrime.gov.in",
                    True,
                    "This preserves your options and uses official channels without rewarding the blackmailer.",
                ),
                ScamOption(
                    "c",
                    "Threaten them back and post their details publicly",
                    False,
                    "Retaliation can escalate the situation and compromise the investigation.",
                ),
            ),
            "Do not pay, do not spread private material, and do not face it alone.",
        ),
    ),
    _lesson(
        "reporting-response",
        "Senior",
        "Report, preserve evidence and recover safely",
        "Academy · Lesson 6",
        "Build a practical incident timeline and avoid 'recovery agent' scams after a loss.",
        8,
        (
            (
                "The first hour matters",
                "Call 1930 if money has left your account. Inform your bank so it can attempt a freeze or dispute. Then file a complaint at cybercrime.gov.in and keep the acknowledgement.",
            ),
            (
                "Build a clean timeline",
                "Write down what happened, when, the amounts, the channel, the phone numbers, UPI IDs or URLs, and the transaction references. Do not alter screenshots.",
            ),
            (
                "Beware recovery fraud",
                "Anyone who guarantees recovery for an upfront fee is exploiting you a second time. Official agencies do not promise outcomes or ask for payment to register a complaint.",
            ),
            (
                "Protect the accounts",
                "Change passwords from a trusted device, enable two-factor authentication, review logged-in sessions and revoke unknown app permissions.",
            ),
        ),
        (
            QuizQuestion(
                "report-q1",
                "Money has just left your account after a UPI fraud. What is the first call?",
                ("A recovery agent on Instagram", "1930 and your bank", "The fraudster to negotiate", "A friend who knows crypto"),
                1,
                "1930 and your bank are the official first steps. Early reporting improves the chance of a freeze, though recovery is never guaranteed.",
            ),
            QuizQuestion(
                "report-q2",
                "A 'cyber recovery expert' guarantees your money back for a 10% upfront fee. What is this?",
                ("A legitimate service", "A likely recovery scam", "A bank requirement", "A government scheme"),
                1,
                "Guaranteed recovery for an upfront fee is a known follow-up fraud.",
            ),
            QuizQuestion(
                "report-q3",
                "Which set is most useful for a complaint?",
                ("Rumours and guesses", "Timeline, amounts, identifiers, transaction references and unaltered screenshots", "Only the fraudster's display name", "Forwarded private images"),
                1,
                "Specific, unaltered evidence helps investigators and your bank.",
            ),
        ),
        ScamExercise(
            "report-ex1",
            "Which post-fraud action is honest and safe?",
            "After losing money to a fake investment app, you receive several offers of help.",
            (
                ScamOption(
                    "a",
                    "Pay a recovery agent who promises a full refund",
                    False,
                    "No one can guarantee recovery. Upfront-fee recovery offers are a second scam.",
                ),
                ScamOption(
                    "b",
                    "Report to 1930 and cybercrime.gov.in, inform your bank, and preserve the evidence",
                    True,
                    "Official reporting is free. Recovery is not guaranteed, but early action is the correct path.",
                ),
                ScamOption(
                    "c",
                    "Post the fraudster's address publicly and confront them",
                    False,
                    "Confrontation can be unsafe and may compromise evidence.",
                ),
            ),
            "Official help is free and makes no recovery guarantee. Treat guarantees as a red flag.",
        ),
    ),
)

_BY_ID = {lesson.id: lesson for lesson in LESSONS}
_EXERCISES = {lesson.exercise.id: lesson.exercise for lesson in LESSONS}


def lessons_for(mode: str) -> tuple[Lesson, ...]:
    """Return lessons for Beginner or Senior mode."""
    if mode == "Beginner":
        return tuple(lesson for lesson in LESSONS if lesson.mode == "Beginner")
    if mode == "Senior":
        return LESSONS
    raise ValueError(f"Unknown academy mode: {mode!r}")


def get_lesson(lesson_id: str) -> Lesson | None:
    return _BY_ID.get(lesson_id)


def get_exercise(exercise_id: str) -> ScamExercise | None:
    return _EXERCISES.get(exercise_id)


def grade_quiz(lesson_id: str, answers: dict[str, int] | None) -> QuizResult:
    """Grade answers supplied by the caller. Nothing is stored."""
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise ValueError(f"Unknown lesson: {lesson_id!r}")
    answers = answers or {}
    results: list[QuestionResult] = []
    for question in lesson.quiz:
        chosen = answers.get(question.id)
        if not isinstance(chosen, int) or not (0 <= chosen < len(question.options)):
            chosen = None
        correct = chosen == question.correct_index
        results.append(
            QuestionResult(
                question_id=question.id,
                chosen=chosen,
                correct_index=question.correct_index,
                correct=correct,
                explanation=question.explanation,
            )
        )
    score = sum(1 for item in results if item.correct)
    total = len(results)
    percent = round(score / total * 100.0, 1) if total else 0.0
    return QuizResult(
        lesson_id=lesson_id,
        score=score,
        total=total,
        percent=percent,
        passed=percent >= 70.0,
        results=tuple(results),
        note=(
            "Score is calculated in memory for this session only. It is not a "
            "certification or a credential."
        ),
    )


def evaluate_exercise(exercise_id: str, choice_id: str) -> ExerciseResult:
    exercise = get_exercise(exercise_id)
    if exercise is None:
        raise ValueError(f"Unknown exercise: {exercise_id!r}")
    chosen = next((option for option in exercise.options if option.id == choice_id), None)
    if chosen is None:
        raise ValueError("Choose one of the listed options.")
    return ExerciseResult(
        exercise_id=exercise_id,
        choice_id=choice_id,
        correct=chosen.correct,
        explanation=chosen.explanation,
        takeaway=exercise.takeaway,
    )


def progress_summary(
    completed_lessons: set[str] | list[str] | tuple[str, ...],
    quiz_percentages: dict[str, float] | None = None,
) -> ProgressSummary:
    completed = {item for item in completed_lessons if item in _BY_ID}
    percentages = [
        float(value)
        for key, value in (quiz_percentages or {}).items()
        if key in _BY_ID and isinstance(value, (int, float))
    ]
    remaining = [lesson.id for lesson in LESSONS if lesson.id not in completed]
    return ProgressSummary(
        completed=len(completed),
        total=len(LESSONS),
        average_percent=round(sum(percentages) / len(percentages), 1) if percentages else None,
        next_lesson=remaining[0] if remaining else None,
        note="Progress is held only in this browser session; nothing is stored on a server.",
    )

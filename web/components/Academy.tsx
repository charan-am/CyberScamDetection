"use client";

import { useEffect, useState } from "react";

const LESSONS = [
  {
    id: "otp",
    title: "Your OTP is a payment key",
    intro:
      "A one-time password authorises an action. Sharing it is effectively doing that action for the scammer.",
    points: [
      "No real bank, police officer or company will ask you to read out an OTP.",
      "A UPI PIN is needed to send money, never to receive money.",
      "If you shared a code, call 1930 and your bank immediately.",
    ],
    question: "A caller says he needs your OTP to reverse a wrong transfer. What is the safe response?",
    options: [
      "Share it, because the transfer was a mistake.",
      "Hang up and call your bank through its official number.",
      "Send only the first four digits.",
    ],
    answer: 1,
    explanation:
      "A wrong transfer is reversed by the bank, not by giving a stranger your OTP. Sharing it can authorise a debit.",
  },
  {
    id: "upi",
    title: "A collect request is not a payment to you",
    intro:
      "Fraudsters send UPI collect requests that look like incoming payments. Approving one sends money out.",
    points: [
      "Read the request direction before approving anything.",
      "Never approve a request you did not expect, even for ₹1.",
      "Check the payee name and amount in your own app.",
    ],
    question: "You receive a UPI request for ₹5,000 from an unknown name. What should you do?",
    options: [
      "Approve it to see what happens.",
      "Reject it and verify the sender independently.",
      "Send ₹1 first to test it.",
    ],
    answer: 1,
    explanation:
      "A collect request is a request to take money from you. Reject unexpected requests and verify the sender through a channel you chose.",
  },
  {
    id: "links",
    title: "Look at the domain, not the logo",
    intro:
      "A padlock means the connection is encrypted. It does not prove that the website is honest.",
    points: [
      "Read the registered domain immediately before the first single slash.",
      "Be careful with lookalike spellings, shorteners and unusual endings.",
      "Never enter a password after arriving from an unexpected message.",
    ],
    question: "Which part of https://secure-bank-login.example.top/verify should you check first?",
    options: [
      "The word secure in the address.",
      "The registered domain, example.top.",
      "The padlock icon only.",
    ],
    answer: 1,
    explanation:
      "The registered domain is the part you can compare with the organisation's real domain. Words like secure or bank can be placed in any subdomain.",
  },
  {
    id: "jobs",
    title: "A real job does not charge you",
    intro:
      "Task, registration, training and refundable-deposit scams use the language of employment.",
    points: [
      "Legitimate employers do not ask candidates to pay to start work.",
      "Be wary of Telegram or WhatsApp-only hiring with daily payouts.",
      "Verify the company on its official website, not a forwarded poster.",
    ],
    question: "A work-from-home offer asks for a ₹999 refundable registration fee. What is the warning sign?",
    options: [
      "The fee is small, so it must be genuine.",
      "A real employer should not require a payment to hire you.",
      "The offer arrived on WhatsApp, which proves it is official.",
    ],
    answer: 1,
    explanation:
      "Upfront fees are a common job-scam pattern. A small amount is still a loss, and 'refundable' is not a guarantee.",
  },
  {
    id: "arrest",
    title: "There is no digital arrest",
    intro:
      "Police and government agencies do not arrest people over a video call or demand money to avoid arrest.",
    points: [
      "Disconnect from the call. Do not stay on it to prove your innocence.",
      "Do not share documents, bank details or screen access.",
      "Verify any notice independently, then call 1930.",
    ],
    question: "A video caller shows a police uniform and demands money to avoid arrest. What is the safest first step?",
    options: [
      "Pay a small amount to show cooperation.",
      "Disconnect and verify through an official channel.",
      "Share your Aadhaar to prove your identity.",
    ],
    answer: 1,
    explanation:
      "This is the digital-arrest pattern. Disconnect, do not pay, and verify through an official police or government channel.",
  },
];

const STORAGE_KEY = "cg-academy-progress";

function readProgress(): string[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.filter((item) => typeof item === "string") : [];
  } catch {
    return [];
  }
}

export function Academy() {
  const [completed, setCompleted] = useState<string[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});

  useEffect(() => {
    setCompleted(readProgress());
  }, []);

  function choose(lessonId: string, index: number, answer: number) {
    setAnswers((current) => ({ ...current, [lessonId]: index }));
    if (index === answer) {
      setCompleted((current) => {
        if (current.includes(lessonId)) return current;
        const next = [...current, lessonId];
        try {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
        } catch {
          // Progress still shows for this visit.
        }
        return next;
      });
    }
  }

  return (
    <div className="academy">
      <div className="academy-progress">
        <div>
          <strong>
            {completed.length} of {LESSONS.length} lessons completed
          </strong>
          <p>Progress is stored only in this browser. No account is needed.</p>
        </div>
        <button
          type="button"
          className="btn btn-small"
          onClick={() => {
            setCompleted([]);
            setAnswers({});
            try {
              localStorage.removeItem(STORAGE_KEY);
            } catch {
              // Nothing else to clear.
            }
          }}
        >
          Reset progress
        </button>
      </div>

      <div className="academy-list">
        {LESSONS.map((lesson, index) => {
          const chosen = answers[lesson.id];
          const correct = chosen === lesson.answer;
          return (
            <details key={lesson.id} className="academy-lesson">
              <summary>
                <span className="academy-number">{index + 1}</span>
                <span>{lesson.title}</span>
                {completed.includes(lesson.id) ? (
                  <span className="chip chip-good">Completed</span>
                ) : null}
              </summary>
              <p>{lesson.intro}</p>
              <ul>
                {lesson.points.map((point) => (
                  <li key={point}>{point}</li>
                ))}
              </ul>
              <fieldset className="academy-quiz">
                <legend>{lesson.question}</legend>
                {lesson.options.map((option, optionIndex) => (
                  <label key={option}>
                    <input
                      type="radio"
                      name={`quiz-${lesson.id}`}
                      checked={chosen === optionIndex}
                      onChange={() => choose(lesson.id, optionIndex, lesson.answer)}
                    />
                    <span>{option}</span>
                  </label>
                ))}
              </fieldset>
              {chosen !== undefined ? (
                <div
                  className={correct ? "callout good" : "callout warn"}
                  role="status"
                >
                  <strong>{correct ? "Correct" : "Not quite"}</strong>
                  <p>{lesson.explanation}</p>
                </div>
              ) : null}
            </details>
          );
        })}
      </div>
    </div>
  );
}

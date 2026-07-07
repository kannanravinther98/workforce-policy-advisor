"""Quick smoke-test for the RAG pipeline (no Streamlit required)."""

from __future__ import annotations

import sys

from rag import ask

EVAL_QUESTIONS = [
  {
    "question": "How many annual leave days do employees with 3 years tenure get?",
    "expect_in_answer": ["18"],
  },
  {
    "question": "What is the maximum leave carry-over allowed?",
    "expect_in_answer": ["5"],
  },
  {
    "question": "What percentage of employees can get an Exceptional rating without VP approval?",
    "expect_in_answer": ["15%"],
  },
  {
    "question": "What is the 2025 target for women in people-manager roles?",
    "expect_in_answer": ["40%"],
  },
  {
    "question": "How many weeks of paid leave does a primary caregiver get?",
    "expect_in_answer": ["16"],
  },
]


def main() -> int:
    print("Workforce Policy Advisor — evaluation\n" + "=" * 40)
    passed = 0

    for i, item in enumerate(EVAL_QUESTIONS, start=1):
        question = item["question"]
        print(f"\n[{i}/{len(EVAL_QUESTIONS)}] Q: {question}")
        result = ask(question)
        answer = result.get("answer", "")
        print(f"A: {answer[:300]}{'...' if len(answer) > 300 else ''}")

        ok = all(token.lower() in answer.lower() for token in item["expect_in_answer"])
        status = "PASS" if ok else "FAIL"
        print(f"   -> {status} (expected: {item['expect_in_answer']})")
        if ok:
            passed += 1

    print(f"\n{'=' * 40}\nResult: {passed}/{len(EVAL_QUESTIONS)} passed")
    return 0 if passed == len(EVAL_QUESTIONS) else 1


if __name__ == "__main__":
    sys.exit(main())

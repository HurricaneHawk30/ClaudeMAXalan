#!/usr/bin/env python3
"""Terminal maths quiz with adaptive difficulty.

Correct answer -> next problem is harder; wrong answer -> easier.
Usage:  python3 maths_quiz.py [--rounds N] [--seed S]
"""
import argparse
import random

MIN_LEVEL, MAX_LEVEL = 1, 5


def make_problem(level, rng):
    """Return (question, answer) for a difficulty level 1..5."""
    if level == 1:
        a, b = rng.randint(1, 20), rng.randint(1, 20)
        return f"{a} + {b}", a + b
    if level == 2:
        a, b = rng.randint(10, 50), rng.randint(1, 30)
        return f"{a} - {b}", a - b
    if level == 3:
        a, b = rng.randint(2, 12), rng.randint(2, 12)
        return f"{a} × {b}", a * b
    if level == 4:
        x, a = rng.randint(1, 12), rng.randint(2, 9)
        b = rng.randint(1, 20)
        return f"Solve for x: {a}x + {b} = {a * x + b}", x
    # level 5: solve a two-sided linear equation with an integer answer
    x = rng.randint(-10, 10)
    a, c = rng.sample(range(2, 10), 2)
    b = rng.randint(-15, 15)
    d = a * x + b - c * x
    return f"Solve for x: {a}x + {b} = {c}x + {d}".replace("+ -", "- "), x


def ask(prompt):
    """Read an integer from the user; None if they quit."""
    while True:
        raw = input(prompt).strip()
        if raw.lower() in {"q", "quit", "exit"}:
            return None
        try:
            return int(raw)
        except ValueError:
            print("  Please type a whole number (or q to quit).")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    level, score, asked = 1, 0, 0
    print("🧮 Maths quiz — type q to stop.\n")

    for n in range(1, args.rounds + 1):
        question, answer = make_problem(level, rng)
        try:
            guess = ask(f"Problem {n} (level {level}): {question} = ")
        except EOFError:
            guess = None
        if guess is None:
            break
        asked += 1
        if guess == answer:
            score += 1
            print("  ✅ Correct!\n")
            level = min(level + 1, MAX_LEVEL)
        else:
            print(f"  ❌ Not quite — the answer is {answer}.\n")
            level = max(level - 1, MIN_LEVEL)

    if asked:
        print(f"Score: {score}/{asked} ({100 * score // asked}%), reached level {level}.")
    print("Bye! 👋")


if __name__ == "__main__":
    main()

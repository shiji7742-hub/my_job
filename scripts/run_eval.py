from pathlib import Path
import json


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    jd_path = root / "eval" / "fixtures" / "jds" / "backend_ai.txt"
    resume_path = root / "eval" / "fixtures" / "resumes" / "candidate_a.md"
    questions_path = root / "eval" / "fixtures" / "questions.json"

    jd_text = jd_path.read_text(encoding="utf-8")
    resume_text = resume_path.read_text(encoding="utf-8")
    questions = json.loads(questions_path.read_text(encoding="utf-8"))

    assert "FastAPI" in jd_text
    assert "FastAPI" in resume_text
    assert len(questions) == 3

    print("evaluation_complete")


if __name__ == "__main__":
    main()

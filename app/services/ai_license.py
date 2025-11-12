from app.models import ChatMessage, LicenseExam
from app.config import settings
from datetime import datetime, timezone, timedelta

async def handle_message(message, user, db):
    """
    This endpoint handles user messages during the license test.
    - If user has no exam, creates one.
    - If message is greeting or start signal → sends first question.
    - Else → evaluates answer and responds accordingly.
    """

    HELSINKI_TZ = timezone(timedelta(hours=2))

    exam = db.query(LicenseExam).filter_by(user_id=user.id).first()
    if not exam:
        exam = LicenseExam(user_id=user.id)
        db.add(exam)
        db.commit()
        db.refresh(exam)

    user_input = message.get("content", "").strip().lower()

    # If greeting or first start
    if not exam.current_question:
        question = await generate_question()
        exam.current_question = question
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "question",
            "question": question,
            "timer_seconds": 7,
            "correct_count": exam.correct_count,
        }

    # Check timer expiry
    elapsed = (datetime.now(datetime.now(HELSINKI_TZ)) - exam.question_issued_at).total_seconds()
    if elapsed > 7:  # 7-second timer
        exam.correct_count = 0
        exam.current_question = None
        db.commit()
        question = await generate_question()
        exam.current_question = question
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "timeout",
            "message": "⏰ Time's up! Restarting from the beginning.",
            "correct_count": 0,
            "next_question": question,
            "timer_seconds": 7,
        }

    # Evaluate answer
    is_correct = await check_answer_with_agent(exam.current_question, user_input)
    if is_correct:
        exam.correct_count += 1
        next_q = await generate_question()
        exam.current_question = next_q
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "correct",
            "message": "✅ Correct!",
            "correct_count": exam.correct_count,
            "next_question": next_q,
            "timer_seconds": 7,
        }
    else:
        exam.correct_count = 0
        exam.current_question = None
        db.commit()
        next_q = await generate_question()
        exam.current_question = next_q
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "wrong",
            "message": "❌ Incorrect. Restarting from the beginning.",
            "correct_count": 0,
            "next_question": next_q,
            "timer_seconds": 7,
        }


async def generate_question():
    """Generate a random license exam question using AI agent."""
    return "This is a new sample question?"  # Placeholder implementation

async def check_answer_with_agent(question, answer):
    """Check the user's answer using an AI agent."""
    # Placeholder implementation: In real scenario, integrate with AI model
    correct_answer = "sample answer"  # This should be derived from the question
    return answer.lower() == correct_answer.lower()
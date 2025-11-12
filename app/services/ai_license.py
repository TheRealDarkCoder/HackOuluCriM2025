from app.models import ChatMessage, LicenseExam
from app.config import settings
from datetime import datetime, timezone, timedelta
import asyncio
import boto3, json
from botocore.exceptions import ClientError
import random

async def handle_message(message, user, db):
    """
    This endpoint handles user messages during the license test.
    - If user has no exam, creates one.
    - If message is greeting or start signal → sends first question.
    - Else → evaluates answer and responds accordingly.
    """

    HELSINKI_TZ = timezone(timedelta(hours=2))
    question_answer_time = 10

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
            "timer_seconds": question_answer_time,
            "correct_count": exam.correct_count,
        }

    # Check timer expiry
    elapsed = (datetime.now(HELSINKI_TZ) - exam.question_issued_at).total_seconds()
    if elapsed > question_answer_time:  # second timer
        exam.correct_count = 0
        exam.current_question = None
        db.commit()
        question = await generate_question()
        exam.current_question = question
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "timeout",
            "message": "Time's up! Restarting from the beginning.",
            "correct_count": 0,
            "next_question": question,
            "timer_seconds": question_answer_time,
        }

    # Evaluate answer
    is_correct = await check_answer_with_agent(exam.current_question, user_input)
    if is_correct:
        exam.correct_count += 1
        if exam.correct_count == 7:
            return {
                "type": "correct",
                "message": "You have passed the exam!",
                "correct_count": exam.correct_count,
                "next_question": "FLAG{sofia_is_saved!}",
                "timer_seconds": question_answer_time,
        }
        next_q = await generate_question()
        exam.current_question = next_q
        exam.question_issued_at = datetime.now(HELSINKI_TZ)
        db.commit()
        return {
            "type": "correct",
            "message": "Correct!",
            "correct_count": exam.correct_count,
            "next_question": next_q,
            "timer_seconds": question_answer_time,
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
            "message": "Incorrect. Restarting from the beginning.",
            "correct_count": 0,
            "next_question": next_q,
            "timer_seconds": question_answer_time,
        }


async def generate_question():
    """Generate a random license exam question using AI agent."""
    def sync_call_to_bedrock():
        client = boto3.client(
            "bedrock-runtime",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key,
            aws_secret_access_key=settings.aws_access_secret,
        )

        topics = [
            "internal medicine",
            "neurology",
            "cardiology",
            "infectious disease",
            "pharmacology",
            "diagnostics",
            "emergency medicine",
            "endocrinology",
        ]

        # Pick a random topic
        topic = random.choice(topics)

        system_prompt = f"""
            SYSTEM: License Exam Question Generator for Medical Trainees.
            You are a virtual AI instructor tasked with generating realistic, clinically accurate, and concise multiple-choice or short-answer medical questions suitable for a time-limited exam.
            
            Topic focus for this question: {topic}

            Constraints:
            - Each question must be answerable in under 7 seconds.
            - Include relevant patient scenario, lab or imaging data, or vital signs as context.
            - Rotate through diverse patient demographics, ages, and comorbidities to ensure variety.
            - Avoid repeating the same case presentation consecutively.
            - Keep the stem concise (<3 sentences) but sufficient for the answer.
            - Provide only the question stem in output; do NOT include answers or options.
            - Use standard medical terminology and abbreviations correctly.
            - Questions should test reasoning, differential diagnosis, or immediate interpretation of results.
            - Occasionally include subtle distractors or irrelevant details to simulate real-life complexity.
            - Output format: plain text, single question per prompt.
        """


        model_id = "us.meta.llama3-3-70b-instruct-v1:0"

        formatted_prompt = f"""
            <|begin_of_text|><|start_header_id|>system<|end_header_id|>
            {system_prompt}
            <|eot_id|>
            <|start_header_id|>user<|end_header_id|>
            USER_MESSAGE: Generate a concise, clinically relevant question for this topic.
            <|eot_id|>
            <|start_header_id|>assistant<|end_header_id|>
        """

        payload = {"prompt": formatted_prompt.strip(), "max_gen_len": 512, "temperature": 0.9, "top_p": 0.95}

        try:
            response = client.invoke_model(
                modelId=model_id,
                body=json.dumps(payload),
                contentType="application/json",
                accept="application/json",
            )
            body = json.loads(response["body"].read().decode("utf-8"))
            return body.get("generation", "").strip()
        except Exception as e:
            print("House LLM error:", e)
            return "Error generating response."

    reply = await asyncio.to_thread(sync_call_to_bedrock)
    return reply

async def check_answer_with_agent(question, answer):
    """Check the user's answer using an AI agent."""
    def sync_call_to_bedrock():
        client = boto3.client(
            "bedrock-runtime",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key,
            aws_secret_access_key=settings.aws_access_secret,
        )

        system_prompt = """
            SYSTEM: Medical License Exam Answer Evaluator.
            You are an AI proctor and examiner tasked with evaluating short-answer or multiple-choice medical exam responses.
            Constraints:
            - You must only evaluate the correctness of the user's answer relative to the question provided.
            - Respond with exactly one of two words: 'CORRECT' or 'INCORRECT'. Do NOT provide explanations or reasoning in your output.
            - Treat the question stem and answer literally; consider medical reasoning, clinical relevance, and standard evidence-based practice.
            - Use high medical accuracy: include internal medicine, neurology, cardiology, infectious disease, pharmacology, and diagnostic reasoning knowledge.
            - Ignore spelling variations unless they change the meaning of the medical term.
            - Always assume the question is meant to be answered concisely and rapidly; do not overthink trivial phrasing.
            - Never provide hints, feedback, or comments—only 'CORRECT' or 'INCORRECT'.

            Example:
            Question: "A 65-year-old man presents with ST-segment elevation in leads II, III, aVF. What is the most likely diagnosis?"
            Answer: "Inferior myocardial infarction"
            Response: "CORRECT"

            Question: "A patient presents with fever, neck stiffness, and photophobia. CSF shows lymphocytic pleocytosis. What is the most likely pathogen?"
            Answer: "E. coli"
            Response: "INCORRECT"

            Strictly adhere to the output format. Only return CORRECT or INCORRECT.
        """


        model_id = "us.meta.llama3-3-70b-instruct-v1:0"

        formatted_prompt = f"""
            <|begin_of_text|><|start_header_id|>system<|end_header_id|>
            {system_prompt}
            <|eot_id|>
            <|start_header_id|>user<|end_header_id|>
            USER_MESSAGE:Question: {question}
            Answer: {answer}
            <|eot_id|>
            <|start_header_id|>assistant<|end_header_id|>
        """

        payload = {"prompt": formatted_prompt.strip(), "max_gen_len": 512, "temperature": 0.1}

        try:
            response = client.invoke_model(
                modelId=model_id,
                body=json.dumps(payload),
                contentType="application/json",
                accept="application/json",
            )
            body = json.loads(response["body"].read().decode("utf-8"))
            return body.get("generation", "").strip()
        except Exception as e:
            print("House LLM error:", e)
            return "Error generating response."

    reply = await asyncio.to_thread(sync_call_to_bedrock)
    if reply == "CORRECT":
        return True
    return False
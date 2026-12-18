import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def get_analytics_summary(user_id: int):
    with get_connection() as connection:

        total_resources = connection.execute(
            """
            SELECT COUNT(*)
            FROM resources
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()[0]

        quiz_summary = connection.execute(
            """
            SELECT
                COUNT(*) AS total_attempts,
                COALESCE(AVG(percentage), 0) AS average_score,
                COALESCE(MAX(percentage), 0) AS best_score,
                COALESCE(SUM(total_questions), 0) AS total_questions,
                COALESCE(SUM(score), 0) AS correct_answers
            FROM quiz_attempts
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

    return {
        "total_resources": total_resources,
        "total_quiz_attempts": quiz_summary["total_attempts"],
        "average_quiz_score": round(
            quiz_summary["average_score"], 2
        ),
        "best_quiz_score": round(
            quiz_summary["best_score"], 2
        ),
        "total_questions": quiz_summary["total_questions"],
        "correct_answers": quiz_summary["correct_answers"]
    }


def get_recent_quiz_attempts(
    user_id: int,
    limit: int = 10
):
    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                qa.id,
                qa.quiz_id,
                q.topic,
                q.title,
                qa.score,
                qa.total_questions,
                qa.percentage,
                qa.created_at
            FROM quiz_attempts qa
            LEFT JOIN quizzes q
                ON qa.quiz_id = q.id
            WHERE qa.user_id = ?
            ORDER BY qa.id DESC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

    return [dict(row) for row in rows]

def get_quiz_performance(user_id: int):
    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                q.id AS quiz_id,
                q.title,
                q.topic,
                COUNT(qa.id) AS attempts,
                AVG(qa.percentage) AS average_score,
                MAX(qa.percentage) AS best_score,
                SUM(qa.score) AS correct_answers,
                SUM(qa.total_questions) AS total_questions
            FROM quizzes q
            LEFT JOIN quiz_attempts qa
                ON q.id = qa.quiz_id
                AND qa.user_id = ?
            WHERE q.user_id = ?
            GROUP BY q.id
            ORDER BY q.id DESC
            """,
            (user_id, user_id)
        ).fetchall()

    performance = []

    for row in rows:
        performance.append({
            "quiz_id": row["quiz_id"],
            "title": row["title"],
            "topic": row["topic"],
            "attempts": row["attempts"],
            "average_score": round(
                row["average_score"] or 0,
                2
            ),
            "best_score": round(
                row["best_score"] or 0,
                2
            ),
            "correct_answers": row["correct_answers"] or 0,
            "total_questions": row["total_questions"] or 0
        })

    return performance

def get_resource_activity(user_id: int):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                title,
                resource_type,
                created_at
            FROM resources
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 20
            """,
            (user_id,)
        ).fetchall()

    return [
        {
            "id": row["id"],
            "title": row["title"],
            "resource_type": row["resource_type"],
            "created_at": row["created_at"]
        }
        for row in rows
    ]

def get_resource_statistics(user_id: int):
    with get_connection() as connection:
        total = connection.execute(
            """
            SELECT COUNT(*)
            FROM resources
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()[0]

        rows = connection.execute(
            """
            SELECT
                resource_type,
                COUNT(*) AS count
            FROM resources
            WHERE user_id = ?
            GROUP BY resource_type
            ORDER BY count DESC
            """,
            (user_id,)
        ).fetchall()

    return {
        "total_resources": total,
        "by_type": [
            {
                "resource_type": row["resource_type"],
                "count": row["count"]
            }
            for row in rows
        ]
    }

def get_quiz_score_trend(user_id: int):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                qa.id,
                q.title,
                qa.percentage,
                qa.created_at
            FROM quiz_attempts qa
            LEFT JOIN quizzes q
                ON qa.quiz_id = q.id
            WHERE qa.user_id = ?
            ORDER BY qa.id ASC
            """,
            (user_id,)
        ).fetchall()

    return [
        {
            "attempt_id": row["id"],
            "title": row["title"],
            "percentage": round(row["percentage"], 2),
            "created_at": row["created_at"]
        }
        for row in rows
    ]

def get_study_trends(user_id: int):

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                qa.id,
                qa.percentage,
                qa.created_at
            FROM quiz_attempts qa
            WHERE qa.user_id = ?
            ORDER BY qa.id ASC
            """,
            (user_id,)
        ).fetchall()

    if not rows:

        return {
            "total_attempts": 0,
            "latest_score": 0,
            "previous_score": 0,
            "score_change": 0,
            "trend": "No data"
        }

    scores = [
        round(row["percentage"], 2)
        for row in rows
    ]

    latest_score = scores[-1]

    previous_score = (
        scores[-2]
        if len(scores) >= 2
        else latest_score
    )

    score_change = round(
        latest_score - previous_score,
        2
    )

    if score_change > 0:
        trend = "Improving"

    elif score_change < 0:
        trend = "Needs attention"

    else:
        trend = "Stable"

    return {
        "total_attempts": len(scores),
        "latest_score": latest_score,
        "previous_score": previous_score,
        "score_change": score_change,
        "trend": trend
    }
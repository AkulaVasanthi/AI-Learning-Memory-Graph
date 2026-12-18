from fastapi import APIRouter, Depends

from app.main import get_current_user

from analytics.analytics_db import (
    get_analytics_summary,
    get_recent_quiz_attempts,
    get_quiz_performance,
    get_resource_activity,
    get_resource_statistics,
    get_quiz_score_trend,
    get_study_trends
)


router = APIRouter(
    prefix="/api/analytics",
    tags=["Analytics"]
)


@router.get("/summary")
def analytics_summary(
    user_id: int = Depends(get_current_user)
):
    summary = get_analytics_summary(
        user_id=user_id
    )

    return {
        "success": True,
        "summary": summary
    }


@router.get("/attempts")
def analytics_attempts(
    user_id: int = Depends(get_current_user)
):
    attempts = get_recent_quiz_attempts(
        user_id=user_id,
        limit=10
    )

    return {
        "success": True,
        "attempts": attempts
    }

@router.get("/quiz-performance")
def quiz_performance(user_id: int = Depends(get_current_user)):
    performance = get_quiz_performance(user_id=user_id)

    return {
        "success": True,
        "performance": performance
    }

@router.get("/resources")
def resource_activity(user_id: int = Depends(get_current_user)):
    resources = get_resource_activity(user_id=user_id)

    return {
        "success": True,
        "resources": resources
    }

@router.get("/resource-statistics")
def resource_statistics(user_id: int = Depends(get_current_user)):
    statistics = get_resource_statistics(user_id=user_id)

    return {
        "success": True,
        "statistics": statistics
    }

@router.get("/quiz-score-trend")
def quiz_score_trend(user_id: int = Depends(get_current_user)):
    trend = get_quiz_score_trend(user_id=user_id)

    return {
        "success": True,
        "trend": trend
    }

@router.get("/study-trends")
def study_trends(user_id: int = Depends(get_current_user)):

    trends = get_study_trends(
        user_id=user_id
    )

    return {
        "success": True,
        "trends": trends
    }
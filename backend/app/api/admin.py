"""
后台管理接口 - 仅供管理员查看使用统计
"""

from fastapi import APIRouter, HTTPException
from typing import Optional

from app.core.usage_tracker import usage_tracker

router = APIRouter()


@router.get("/admin/stats")
async def get_usage_stats():
    """
    获取使用统计信息（后台管理）
    访问地址: http://localhost:8000/api/admin/stats
    """
    return usage_tracker.get_stats()


@router.get("/admin/stats/daily")
async def get_daily_stats(date: Optional[str] = None):
    """
    获取每日统计详情
    访问地址: http://localhost:8000/api/admin/stats/daily?date=2026-05-30
    """
    return usage_tracker.get_daily_report(date)


@router.get("/admin/stats/trend")
async def get_usage_trend(days: int = 7):
    """
    获取使用趋势
    访问地址: http://localhost:8000/api/admin/stats/trend?days=7
    """
    return {
        "trend": usage_tracker.get_usage_trend(days),
        "days": days
    }


@router.get("/admin/dashboard")
async def get_dashboard():
    """
    获取仪表盘数据（汇总）
    访问地址: http://localhost:8000/api/admin/dashboard
    """
    stats = usage_tracker.get_stats()
    trend = usage_tracker.get_usage_trend(7)

    # 计算今日数据
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    today_data = usage_tracker.get_daily_report(today)

    return {
        "summary": stats["summary"],
        "today": {
            "date": today,
            "detections": today_data.get("count", 0),
            "word_count": today_data.get("word_count", 0)
        },
        "recent_detections": stats["recent_detections"],
        "trend": trend
    }

"""
使用次数记录器 - 后台统计
记录每次检测的详细信息，仅管理员可见
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class UsageTracker:
    """使用次数跟踪器"""

    def __init__(self):
        # 存储文件路径
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)

        self.usage_file = self.data_dir / "usage_stats.json"
        self.daily_file = self.data_dir / "daily_stats.json"

        # 初始化数据
        self.stats = self._load_stats()
        self.daily_stats = self._load_daily_stats()

    def _load_stats(self) -> Dict[str, Any]:
        """加载统计数据"""
        if self.usage_file.exists():
            try:
                with open(self.usage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[UsageTracker] 加载统计数据失败: {e}")

        return {
            "total_detections": 0,
            "total_files_processed": 0,
            "total_word_count": 0,
            "detections": [],
            "first_record": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }

    def _load_daily_stats(self) -> Dict[str, Any]:
        """加载每日统计"""
        if self.daily_file.exists():
            try:
                with open(self.daily_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[UsageTracker] 加载每日统计失败: {e}")

        return {}

    def _save_stats(self):
        """保存统计数据"""
        try:
            self.stats["last_updated"] = datetime.now().isoformat()
            with open(self.usage_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[UsageTracker] 保存统计数据失败: {e}")

    def _save_daily_stats(self):
        """保存每日统计"""
        try:
            with open(self.daily_file, 'w', encoding='utf-8') as f:
                json.dump(self.daily_stats, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[UsageTracker] 保存每日统计失败: {e}")

    def record_detection(self, filename: str, word_count: int, aigc_rate: float,
                        client_ip: str = "unknown", user_agent: str = "") -> str:
        """
        记录一次检测

        Args:
            filename: 文件名
            word_count: 字数
            aigc_rate: AIGC率
            client_ip: 客户端IP
            user_agent: 用户代理

        Returns:
            record_id: 记录ID
        """
        record_id = f"DET{datetime.now().strftime('%Y%m%d%H%M%S')}{len(self.stats['detections']):04d}"

        record = {
            "id": record_id,
            "timestamp": datetime.now().isoformat(),
            "filename": filename,
            "word_count": word_count,
            "aigc_rate": aigc_rate,
            "client_ip": client_ip,
            "user_agent": user_agent[:100] if user_agent else "",  # 限制长度
            "date": datetime.now().strftime("%Y-%m-%d")
        }

        # 更新总统计
        self.stats["total_detections"] += 1
        self.stats["total_files_processed"] += 1
        self.stats["total_word_count"] += word_count
        self.stats["detections"].append(record)

        # 只保留最近1000条记录
        if len(self.stats["detections"]) > 1000:
            self.stats["detections"] = self.stats["detections"][-1000:]

        # 更新每日统计
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in self.daily_stats:
            self.daily_stats[today] = {
                "count": 0,
                "word_count": 0,
                "files": []
            }

        self.daily_stats[today]["count"] += 1
        self.daily_stats[today]["word_count"] += word_count
        self.daily_stats[today]["files"].append({
            "time": datetime.now().strftime("%H:%M:%S"),
            "filename": filename,
            "word_count": word_count,
            "aigc_rate": aigc_rate
        })

        # 只保留最近30天的数据
        cutoff_date = (datetime.now() - __import__('datetime').timedelta(days=30)).strftime("%Y-%m-%d")
        self.daily_stats = {k: v for k, v in self.daily_stats.items() if k >= cutoff_date}

        # 保存
        self._save_stats()
        self._save_daily_stats()

        print(f"[UsageTracker] 记录检测: {filename} (字数: {word_count}, AIGC率: {aigc_rate}%)")

        return record_id

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "summary": {
                "total_detections": self.stats["total_detections"],
                "total_files_processed": self.stats["total_files_processed"],
                "total_word_count": self.stats["total_word_count"],
                "first_record": self.stats["first_record"],
                "last_updated": self.stats["last_updated"]
            },
            "recent_detections": self.stats["detections"][-20:],  # 最近20条
            "daily_stats": self.daily_stats
        }

    def get_daily_report(self, date: Optional[str] = None) -> Dict[str, Any]:
        """获取每日报告"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        return self.daily_stats.get(date, {
            "count": 0,
            "word_count": 0,
            "files": []
        })

    def get_usage_trend(self, days: int = 7) -> List[Dict[str, Any]]:
        """获取使用趋势"""
        trend = []
        for i in range(days - 1, -1, -1):
            date = (datetime.now() - __import__('datetime').timedelta(days=i)).strftime("%Y-%m-%d")
            day_data = self.daily_stats.get(date, {"count": 0, "word_count": 0})
            trend.append({
                "date": date,
                "count": day_data.get("count", 0),
                "word_count": day_data.get("word_count", 0)
            })

        return trend


# 全局实例
usage_tracker = UsageTracker()

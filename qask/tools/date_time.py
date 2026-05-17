"""日期时间工具"""

from datetime import datetime, date, timezone
import time


def _get_time_info() -> dict:
    """获取当前日期和时间信息"""
    now = datetime.now()
    utc_now = datetime.now(timezone.utc)
    tz_name = time.tzname[time.daylight if time.localtime().tm_isdst else 0]

    weekdays_cn = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    weekday_cn = weekdays_cn[now.weekday()]

    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": weekday_cn,
        "timestamp": int(time.time()),
        "timezone": tz_name,
        "utc_time": utc_now.strftime("%Y-%m-%d %H:%M:%S UTC"),
    }


date_time_tool = {
    "name": "get_current_datetime",
    "desc": "获取当前日期和时间",
    "schema": {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "获取当前的日期、时间、星期、时区等信息",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    "fn": _get_time_info,
}

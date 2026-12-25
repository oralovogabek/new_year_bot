from datetime import datetime
from zoneinfo import ZoneInfo

def remaining():
    now = datetime.now(ZoneInfo("Asia/Tashkent"))
    target = datetime(now.year + 1, 1, 1, tzinfo=ZoneInfo("Asia/Tashkent"))
    delta = target - now
    seconds = max(0, int(delta.total_seconds()))
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    return days, hours, minutes, seconds

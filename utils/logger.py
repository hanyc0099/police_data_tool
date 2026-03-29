"""
日志记录工具
"""
import datetime
from typing import List, Optional, Callable


class Logger:
    """日志记录器"""

    def __init__(self, callback: Optional[Callable] = None):
        """
        Args:
            callback: 日志回调函数，用于更新UI
        """
        self.logs: List[str] = []
        self.callback = callback

    def log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [{level}] {message}"
        self.logs.append(entry)
        if self.callback:
            self.callback(entry)

    def info(self, message: str):
        self.log(message, "INFO")

    def warning(self, message: str):
        self.log(message, "WARN")

    def error(self, message: str):
        self.log(message, "ERROR")

    def get_logs(self, limit: int = 100) -> List[str]:
        """获取最近的日志"""
        return self.logs[-limit:]

    def clear(self):
        """清空日志"""
        self.logs.clear()

    def export(self, file_path: str):
        """导出日志到文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.logs))

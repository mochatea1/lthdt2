"""Logger - Ghi log hệ thống"""

from datetime import datetime
from pathlib import Path


class LogLevel:
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"


class LogEntry:
    
    def __init__(self, level, user, action, details="", timestamp=None):
        self.level = level
        self.user = user
        self.action = action
        self.details = details
        self.timestamp = timestamp or datetime.now()
    
    def __str__(self):
        time_str = self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        details_str = f" - {self.details}" if self.details else ""
        return f"[{time_str}] [{self.level}] {self.user}: {self.action}{details_str}"


class Logger:
    
    def __init__(self, log_file=None):
        self.log_file = log_file
        self._logs = []
        
        if log_file:
            Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    def _add_log(self, level, user, action, details=""):
        entry = LogEntry(level, user, action, details)
        self._logs.append(entry)
        
        if self.log_file:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(str(entry) + '\n')
        
        return entry
    
    def info(self, user, action, details=""):
        # Log thông tin thường
        return self._add_log(LogLevel.INFO, user, action, details)
    
    def success(self, user, action, details=""):
        # Log hành động thành công
        return self._add_log(LogLevel.SUCCESS, user, action, details)
    
    def warning(self, user, action, details=""):
        # Log cảnh báo
        return self._add_log(LogLevel.WARNING, user, action, details)
    
    def error(self, user, action, details=""):
        # Log lỗi
        return self._add_log(LogLevel.ERROR, user, action, details)
    
    def get_all(self):
        # Lấy tất cả logs
        return self._logs.copy()
    
    def get_recent(self, limit=20):
        # Lấy logs mới nhất
        return self._logs[-limit:]
    
    def get_by_user(self, username):
        # Lấy logs của một user
        return [log for log in self._logs if log.user == username]
    
    def get_errors(self):
        # Lấy các log lỗi
        return [log for log in self._logs if log.level == LogLevel.ERROR]
    
    def clear(self):
        # Xóa tất cả logs
        self._logs.clear()


# Global logger
_global_logger = None

def get_logger(log_file="logs/system.log"):
    # Lấy global logger instance
    global _global_logger
    if _global_logger is None:
        _global_logger = Logger(log_file)
    return _global_logger
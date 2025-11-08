# core/logging.py
import logging
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

class SemanticLogger:
    """
    Семантическая система логирования с поддержкой контекстных тегов
    и структурированного вывода
    """
    
    def __init__(self, name: str, log_file: Optional[str] = None, level: str = "INFO"):
        """
        Инициализация логгера
        
        Args:
            name: имя логгера
            log_file: путь к файлу логов (опционально)
            level: уровень логирования (DEBUG, INFO, WARNING, ERROR)
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level))
        
        # Форматтер с контекстными тегами
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] [%(context_tags)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Консольный обработчик
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Файловый обработчик (если указан)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(str(log_path))
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def _log_with_context(self, level: str, message: str, context: Dict[str, Any] = None):
        """Внутренний метод логирования с контекстом"""
        context = context or {}
        context_tags = ",".join([f"{k}={v}" for k, v in context.items()])
        
        extra = {
            'context_tags': context_tags or 'none'
        }
        
        getattr(self.logger, level.lower())(message, extra=extra)
    
    def debug(self, message: str, context: Dict[str, Any] = None):
        """Детальное логирование для отладки"""
        self._log_with_context("DEBUG", message, context)
    
    def info(self, message: str, context: Dict[str, Any] = None):
        """Информационные сообщения"""
        self._log_with_context("INFO", message, context)
    
    def warning(self, message: str, context: Dict[str, Any] = None):
        """Предупреждения"""
        self._log_with_context("WARNING", message, context)
    
    def error(self, message: str, context: Dict[str, Any] = None):
        """Ошибки"""
        self._log_with_context("ERROR", message, context)
    
    def critical(self, message: str, context: Dict[str, Any] = None):
        """Критические ошибки"""
        self._log_with_context("CRITICAL", message, context)
    
    def log_function_call(self, func_name: str, args: Dict[str, Any], 
                         result: Any = None, error: Exception = None):
        """
        Логирование вызова функции с семантическими маркерами
        
        Args:
            func_name: имя функции
            args: аргументы вызова
            result: результат (опционально)
            error: исключение если произошла ошибка
        """
        context = {
            'function': func_name,
            'call_type': 'error' if error else 'success'
        }
        
        if error:
            self.error(
                f"<end-function-call-{func_name}>, success=False, error={str(error)}",
                context=context
            )
        else:
            self.info(
                f"<end-function-call-{func_name}>, success=True, result_size={len(str(result)) if result else 0}",
                context=context
            )

<begin-logger-factory>
def create_logger(module_name: str) -> SemanticLogger:
    """
    Фабрика для создания логгеров с единообразной конфигурацией
    
    Args:
        module_name: имя модуля для логгера
    
    Returns:
        SemanticLogger: настроенный логгер
    """
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Определяем уровень логирования из окружения
    log_level = "DEBUG" if "DEBUG_MODE" in globals() else "INFO"
    
    return SemanticLogger(
        name=module_name,
        log_file=str(log_dir / f"{module_name}_{datetime.now().strftime('%Y%m%d')}.log"),
        level=log_level
    )
<end-logger-factory>


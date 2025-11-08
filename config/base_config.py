# config/base_config.py
import os
from pathlib import Path
from typing import Dict, Any, List

class Config:
    """
    Базовая конфигурация системы с поддержкой семантических маркеров
    для будущих модификаций
    """
    
    # <begin-config-core>
    PROJECT_ROOT = Path(__file__).parent.parent
    MODEL_DIR = PROJECT_ROOT / "models"
    LOG_DIR = PROJECT_ROOT / "logs"
    OUTPUT_DIR = PROJECT_ROOT / "output"
    # <end-config-core>
    
    # <begin-config-asr>
    ASR_MODEL = "large-v3"
    ASR_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    ASR_COMPUTE_TYPE = "float16" if ASR_DEVICE == "cuda" else "float32"
    ASR_BEAM_SIZE = 5
    # <end-config-asr>
    
    # <begin-config-vad>
    VAD_MODEL = "silero_vad"
    VAD_THRESHOLD = 0.5
    VAD_MIN_SPEECH_DURATION_MS = 250
    VAD_MIN_SILENCE_DURATION_MS = 1000
    # <end-config-vad>
    
    # <begin-config-diarization>
    # Hugging Face token (замените на ваш)
    HUGGINGFACE_TOKEN = os.getenv("HF_TOKEN", "hf_your_token_here")
    DIARIZATION_MODEL = "pyannote/speaker-diarization-3.1"
    # <end-config-diarization>
    
    # <begin-config-postprocessing>
    MIN_SEGMENT_DURATION = 0.5  # секунды
    MERGE_GAP_THRESHOLD = 1.0   # секунды
    # <end-config-postprocessing>
    
    # <begin-config-formats>
    SUPPORTED_FORMATS = [".mp4", ".wav", ".mp3", ".webm", ".aac", ".m4a", ".ogg", ".flac"]
    # <end-config-formats>
    
    @classmethod
    def validate_config(cls) -> bool:
        """
        Валидация конфигурации перед запуском
        
        Returns:
            bool: True если конфигурация валидна
        """
        # <begin-config-validation>
        valid = True
        errors = []
        
        # Проверка Hugging Face токена
        if cls.HUGGINGFACE_TOKEN == "hf_your_token_here":
            errors.append("HUGGINGFACE_TOKEN не настроен")
            valid = False
        
        # Проверка существования директорий
        for dir_name, dir_path in [
            ("MODEL_DIR", cls.MODEL_DIR),
            ("LOG_DIR", cls.LOG_DIR),
            ("OUTPUT_DIR", cls.OUTPUT_DIR)
        ]:
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                if not dir_path.exists():
                    raise Exception(f"Не удалось создать {dir_name}")
            except Exception as e:
                errors.append(f"Ошибка создания {dir_name}: {str(e)}")
                valid = False
        
        # Логирование ошибок
        if not valid:
            logger = create_logger("config_validator")
            for error in errors:
                logger.error(f"CONFIG_VALIDATION_ERROR: {error}")
        # <end-config-validation>
        
        return valid

<begin-config-factory>
def get_config() -> Config:
    """
    Фабрика для получения конфигурации с учетом окружения
    
    Returns:
        Config: настроенная конфигурация
    """
    # <begin-config-environment-detection>
    # Определяем окружение из переменных
    env = os.getenv("APP_ENV", "development").lower()
    
    if env == "production":
        from .production_config import ProductionConfig
        return ProductionConfig
    elif env == "testing":
        from .testing_config import TestingConfig
        return TestingConfig
    # <end-config-environment-detection>
    
    return Config
<end-config-factory>


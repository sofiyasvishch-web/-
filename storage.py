import time
from config import TTL_SECONDS

pending_messages = {}


def _cleanup():
    """Удаляет просроченные сообщения из памяти."""
    now = time.time()
    expired = [
        mid for mid, data in pending_messages.items()
        if now - data["timestamp"] > TTL_SECONDS
    ]
    for mid in expired:
        del pending_messages[mid]


def add_pending(msg_id, text, sender_id, chat_id):
    """Добавляет сообщение в ожидание."""
    _cleanup()
    pending_messages[msg_id] = {
        "text": text,
        "sender_id": sender_id,
        "chat_id": chat_id,
        "timestamp": time.time(),
        "locked": False
    }


def get_pending(msg_id):
    """Получает данные отложенного сообщения."""
    _cleanup()
    return pending_messages.get(msg_id)


def remove_pending(msg_id):
    """Удаляет сообщение из ожидания."""
    pending_messages.pop(msg_id, None)


def set_locked(msg_id):
    """Помечает сообщение как заблокированное (для шифрования)."""
    if msg_id in pending_messages:
        pending_messages[msg_id]["locked"] = True
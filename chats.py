"""
Saved chats: one JSON file per chat, so a damaged file can only ever affect its own chat.
No Kivy here; all calls are made from the UI thread.
"""
import json
import os
import re
import time
import uuid

VERSION = 1
MODEL_MESSAGES = 40  # most messages handed back to the model (it trims further to fit its context)


def write_json(path, data):
    """Atomic: a crash leaves either the old file or the new one, never half of one."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f)  # ASCII escapes: even a stray surrogate character can be saved
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def new_chat():
    now = time.time()
    return {"version": VERSION, "id": uuid.uuid4().hex, "title": "", "created": now, "updated": now,
            "messages": []}


def message(role, content, shown=None):
    """content is what the model reads; shown is the bubble text if it differs (attachments)."""
    result = {"role": role, "content": content, "time": time.time()}
    if shown is not None and shown != content:
        result["shown"] = shown
    return result


def make_title(text):
    lines = [line for line in text.split("\n") if line.strip() and not line.startswith("Attached: ")]
    return " ".join((lines[0] if lines else text).split())[:40] or "Chat"


def model_history(messages):
    """Complete question + answer pairs only (an interrupted question has no answer)."""
    history = []
    for question, answer in zip(messages, messages[1:]):
        if question["role"] == "user" and answer["role"] == "assistant":
            history += [{"role": m["role"], "content": m["content"]} for m in (question, answer)]
    return history[-MODEL_MESSAGES:]


def _valid(chat, chat_id):
    def number(value):
        return isinstance(value, (int, float)) and 0 <= value < 4e9

    return (isinstance(chat, dict) and chat.get("id") == chat_id and isinstance(chat.get("title"), str)
            and number(chat.get("updated")) and isinstance(chat.get("messages"), list)
            and all(isinstance(m, dict) and m.get("role") in ("user", "assistant")
                    and isinstance(m.get("content"), str) and isinstance(m.get("shown", ""), str)
                    and number(m.get("time")) for m in chat["messages"]))


class ChatStore:
    def __init__(self, folder):
        self.folder = folder
        self.damaged = 0  # files set aside since the start

    def _path(self, chat_id):
        if not isinstance(chat_id, str) or not re.fullmatch(r"[0-9a-f]{32}", chat_id):
            return None
        return os.path.join(self.folder, chat_id + ".json")

    def load(self, chat_id):
        """The chat, or None. A damaged file is renamed to *.corrupt, not deleted."""
        path = self._path(chat_id)
        if not path:
            return None
        try:
            with open(path, encoding="utf-8") as f:
                chat = json.load(f)
        except OSError:
            return None  # missing or temporarily unreadable: leave it alone
        except (ValueError, RecursionError):
            chat = None
        if isinstance(chat, dict) and isinstance(chat.get("version"), int) and chat["version"] > VERSION:
            return None  # written by a newer app version: not damaged
        if _valid(chat, chat_id):
            return chat
        try:
            os.replace(path, path + ".corrupt")
            self.damaged += 1
        except OSError:
            pass
        return None

    def save(self, chat):
        path = self._path(chat["id"])
        try:
            write_json(path, chat)
            return True
        except OSError as e:
            print(f"[QwenChat] could not save the chat: {e}")
            return False

    def delete(self, chat_id):
        path = self._path(chat_id)
        try:
            if path:
                os.remove(path)
            return True
        except FileNotFoundError:
            return True
        except OSError:
            return False

    def list(self):
        """Newest first."""
        try:
            names = os.listdir(self.folder)
        except OSError:
            return []
        found = (self.load(name[:-5]) for name in names if name.endswith(".json"))
        return sorted((c for c in found if c), key=lambda c: c["updated"], reverse=True)

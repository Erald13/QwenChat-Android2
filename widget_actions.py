"""What a tap on the home screen widget does inside the app."""

PREFIX = "org.offlineai.qwenchat.widget."

# Text put in the message box (never sent automatically). Only these fixed strings are used:
# nothing is read from the intent except which button it was.
PROMPTS = {
    "NEW_CHAT": "",
    "EXPLAIN": "Explain in simple words: ",
    "TRANSLATE": "Translate into English: ",
    "WRITE": "Write a short message about: ",
}


def widget_command(action):
    """The button name for a widget intent action, or None for any other intent."""
    if not action or not action.startswith(PREFIX):
        return None
    name = action[len(PREFIX):]
    return name if name in PROMPTS else None


def merge_prompt(prompt, draft):
    """Keeps what the user had already typed, after the new prompt."""
    for old in PROMPTS.values():
        if old and draft.startswith(old):
            draft = draft[len(old):]
            break
    return prompt + draft

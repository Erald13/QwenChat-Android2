"""Attached files: reading them and fitting their text into the model's small context."""
import os

IMAGE_TYPES = (".png", ".jpg", ".jpeg")
TEXT_TYPES = (".txt", ".md", ".markdown")
MAX_FILES = 3
MAX_BYTES = 10 * 1024 * 1024
PDF_PAGES = 20
OCR_PAGES = 3


class AttachmentError(Exception):
    """Its message is shown to the user."""


def kind_of(name):
    ext = os.path.splitext(name)[1].lower()
    if ext in IMAGE_TYPES:
        return "image"
    if ext in TEXT_TYPES:
        return "text"
    if ext == ".pdf":
        return "pdf"
    raise AttachmentError("unsupported type (use PNG, JPG, PDF, TXT or MD)")


def decode_text(data):
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", "replace")
    if b"\0" in data:
        raise AttachmentError("this doesn't look like a text file")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def pdf_text(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    if reader.is_encrypted and not reader.decrypt(""):
        raise AttachmentError("the PDF is password protected")
    parts, size = [], 0
    for page in reader.pages[:PDF_PAGES]:
        parts.append(page.extract_text() or "")
        size += len(parts[-1])
        if size > 20000:  # far more than the model can take
            break
    return "\n".join(parts)


def extract(path, kind, helper=None):
    """The text of a file. helper is the Java FileHelper (OCR), None on a PC."""
    if kind == "text":
        with open(path, "rb") as f:
            text = decode_text(f.read())
    elif kind == "pdf":
        text = pdf_text(path)
        if not text.strip() and helper:  # scanned pages
            text = helper.ocrPdf(path, OCR_PAGES)
    else:
        text = helper.ocrImage(path)
    text = text.strip()
    if not text:
        raise AttachmentError("no text found. The model can't see pictures, only read text in them"
                              if kind == "image" else "no readable text found")
    return text


def cost(char):
    """Rough tokens per character: English is about 3.5 characters a token, CJK about 1."""
    return 0.3 if ord(char) < 128 else 1.0


def truncate(text, tokens):
    used = 0.0
    for i, char in enumerate(text):
        used += cost(char)
        if used > tokens:
            return text[:i], True
    return text, False


def build_prompt(question, files, n_ctx):
    """files: [(name, kind, text)]. Returns (message for the model, names that were cut)."""
    left = n_ctx // 2
    parts, cut = [], []
    for i, (name, kind, text) in enumerate(files):
        text, was_cut = truncate(text, left // (len(files) - i))
        left -= int(sum(map(cost, text)))
        if was_cut:
            cut.append(name)
            text += "\n[rest of file left out]"
        source = "text read from an image" if kind == "image" else "file"
        parts.append(f"--- {source}: {name} ---\n{text}\n--- end of {name} ---")
    return "\n\n".join(parts + [question]), cut

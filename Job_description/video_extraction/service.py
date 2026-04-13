import re


class VideoExtractionService:
    """
    Lightweight, dependency-free extractor that turns a transcript into a short,
    professional summary string.
    """

    def __init__(self, max_sentences: int = 3, max_chars: int = 400):
        self.max_sentences = max(1, int(max_sentences))
        self.max_chars = max(50, int(max_chars))

    def extract_professional_summary(self, transcript: str) -> str:
        if not isinstance(transcript, str):
            raise ValueError("transcript must be a string")

        text = re.sub(r"\s+", " ", transcript).strip()
        if not text:
            return ""

        # Simple sentence splitting; keeps dependencies minimal.
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        summary = " ".join(sentences[: self.max_sentences])

        if len(summary) > self.max_chars:
            summary = summary[: self.max_chars].rstrip()
            if " " in summary:
                summary = summary.rsplit(" ", 1)[0]

        return summary

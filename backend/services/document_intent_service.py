
import re


def detect_document_intent(question: str):

    text = question.lower().strip()

    summary_patterns = [
        r"\bsummarize\b",
        r"\bsummarise\b",
        r"\bsummary\b",
        r"\boverview\b",
        r"\bmain concepts\b",
        r"\bmain points\b",
        r"\bkey takeaways\b",
        r"\bwhat is (this|the) (pdf|document) about\b",
        r"\bwhat does (this|the) (pdf|document) contain\b",
        r"\bwhat is the content\b",
        r"\bexplain (this|the) (pdf|document)\b",
        r"\bbriefly explain (this|the) (pdf|document)\b"
    ]

    for pattern in summary_patterns:

        if re.search(pattern, text):
            return "summary"

    return "question_answering"

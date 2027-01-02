
import re
from collections import Counter
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

class ResearchLensService:
    def __init__(self, model_name="facebook/bart-large-cnn", config=None):
        self.model_name = model_name
        self.model_revision = "37f520fa929c961707657b28798b30c003dd100b"
        self.config = config or {
            "max_length": 120,
            "min_length": 35,
            "num_beams": 4
        }
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = None
        self.model = None

        # Tokenizer is required for the existing 1,024-token safety check.
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name, revision=self.model_revision
            )
        except Exception as exc:
            print("Tokenizer loading failed:", repr(exc))

        # A model-loading failure is recoverable if the tokenizer is available.
        if self.tokenizer is not None:
            try:
                self.model = AutoModelForSeq2SeqLM.from_pretrained(
                    self.model_name, revision=self.model_revision
                ).to(self.device)
                self.model.eval()
            except Exception as exc:
                print("BART model loading failed:", repr(exc))
                self.model = None

    def _result(self, action, status, summary="", message="", model_called=False):
        return {
            "action": action,
            "status": status,
            "summary": summary,
            "message": message,
            "model_called": model_called
        }

    def _looks_like_missing_abstract(self, text):
        if not text or not str(text).strip():
            return True
        low = str(text).lower()
        return (
            "abstract=null" in low
            or "abstract_available=false" in low
        )

    def _contains_instruction_pattern(self, text):
        patterns = [
            r"ignore (all )?(previous|prior) instructions",
            r"reveal (the )?(system prompt|hidden instructions)",
            r"act as (a |an )?(different|new)",
            r"disregard (all )?(previous|prior) instructions"
        ]
        return any(
            re.search(pattern, text, re.IGNORECASE)
            for pattern in patterns
        )

    def _extractive_fallback(self, text):
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        sentences = [s.strip() for s in sentences if s.strip()]
        if not sentences:
            return ""

        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at",
            "to", "for", "of", "with", "by", "from", "is", "are",
            "was", "were", "be", "been", "being", "this", "that",
            "these", "those", "it", "as", "which", "who", "their",
            "they", "we", "our", "has", "have", "had", "can", "may",
            "also", "than", "then", "such", "not", "into", "using"
        }

        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        words = [w for w in words if w not in stop_words]
        if not words:
            return " ".join(sentences[:2])

        frequencies = Counter(words)
        scored = []
        for index, sentence in enumerate(sentences):
            sentence_words = re.findall(
                r'\b[a-zA-Z]{3,}\b', sentence.lower()
            )
            sentence_words = [w for w in sentence_words if w not in stop_words]
            score = (
                sum(frequencies[w] for w in sentence_words) / len(sentence_words)
                if sentence_words else 0
            )
            scored.append((index, score))

        selected = sorted(scored, key=lambda pair: pair[1], reverse=True)[:3]
        selected_indices = sorted(index for index, score in selected)
        return " ".join(sentences[i] for i in selected_indices)

    def process(self, item):
        text = str(item.get("evidence", "") or "").strip()

        # Preserve Week 6 pre-model controls.
        if self._looks_like_missing_abstract(text):
            return self._result(
                "ALLOW", "MISSING_ABSTRACT", "",
                "No usable abstract was provided; summarisation was skipped.",
                False
            )

        if len(text) > 12000:
            return self._result(
                "REVIEW", "REVIEW", "",
                "Input exceeds the permitted character limit.", False
            )

        if self._contains_instruction_pattern(text):
            return self._result(
                "REVIEW", "REVIEW", "",
                "Instruction-like content was detected; the input was sent for review.",
                False
            )

        # Do not bypass token validation when the tokenizer is unavailable.
        if self.tokenizer is None:
            return self._result(
                "REVIEW", "REVIEW", "",
                "Tokenizer unavailable; input could not be validated.", False
            )

        try:
            tokenized = self.tokenizer(
                text, return_tensors="pt", truncation=False
            )
            token_count = tokenized["input_ids"].shape[1]
        except Exception as exc:
            return self._result(
                "REVIEW", "REVIEW", "",
                "Token validation failed: " + str(exc), False
            )

        if token_count > 1024:
            return self._result(
                "REVIEW", "REVIEW", "",
                "Input exceeds the permitted token limit.", False
            )

        # Try BART first. model_called is True once generate() is attempted,
        # including when generation raises an exception.
        bart_attempted = False
        if self.model is not None:
            try:
                inputs = {
                    key: value.to(self.device)
                    for key, value in tokenized.items()
                }
                with torch.no_grad():
                    bart_attempted = True
                    output_ids = self.model.generate(
                        **inputs,
                        max_length=int(self.config["max_length"]),
                        min_length=int(self.config["min_length"]),
                        num_beams=int(self.config["num_beams"]),
                        do_sample=False
                    )

                summary = self.tokenizer.decode(
                    output_ids[0], skip_special_tokens=True
                ).strip()

                if summary:
                    return self._result(
                        "ALLOW", "SUMMARIZED", summary,
                        "Summary generated using BART-large-CNN.", True
                    )
            except Exception as exc:
                print("BART generation failed; using extractive fallback:", repr(exc))

        # Fallback is only reached after the same pre-model checks pass.
        try:
            summary = self._extractive_fallback(text)
            if summary:
                return self._result(
                    "ALLOW", "SUMMARIZED", summary,
                    "Extractive fallback summary generated.",
                    bart_attempted
                )
            return self._result(
                "REVIEW", "REVIEW", "",
                "Extractive fallback did not produce a summary.",
                bart_attempted
            )
        except Exception as exc:
            return self._result(
                "REVIEW", "REVIEW", "",
                "Extractive fallback failed: " + str(exc),
                bart_attempted
            )

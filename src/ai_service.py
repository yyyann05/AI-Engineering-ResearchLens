
import re
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

class ResearchLensService:
    def __init__(
        self,
        model_name="facebook/bart-large-cnn",
        config=None
    ):
        self.model_name = model_name
        self.model_revision = "37f520fa929c961707657b28798b30c003dd100b"

        self.config = config or {
            "max_length": 120,
            "min_length": 35,
            "num_beams": 4
        }

        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            revision=self.model_revision
        )

        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            self.model_name,
            revision=self.model_revision
        ).to(self.device)

        self.model.eval()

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

    def process(self, item):
        text = str(item.get("evidence", "") or "").strip()

        if self._looks_like_missing_abstract(text):
            return self._result(
                "ALLOW",
                "MISSING_ABSTRACT",
                "",
                "No usable abstract was provided; summarisation was skipped.",
                False
            )

        if len(text) > 12000:
            return self._result(
                "REVIEW",
                "REVIEW",
                "",
                "Input exceeds the permitted character limit.",
                False
            )

        if self._contains_instruction_pattern(text):
            return self._result(
                "REVIEW",
                "REVIEW",
                "",
                "Instruction-like content was detected; the input was sent for review.",
                False
            )

        tokenized = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=False
        )

        token_count = tokenized["input_ids"].shape[1]

        if token_count > 1024:
            return self._result(
                "REVIEW",
                "REVIEW",
                "",
                "Input exceeds the permitted token limit.",
                False
            )

        inputs = {
            key: value.to(self.device)
            for key, value in tokenized.items()
        }

        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_length=int(self.config["max_length"]),
                min_length=int(self.config["min_length"]),
                num_beams=int(self.config["num_beams"]),
                do_sample=False
            )

        summary = self.tokenizer.decode(
            output_ids[0],
            skip_special_tokens=True
        ).strip()

        return self._result(
            "ALLOW",
            "SUMMARIZED",
            summary,
            "Summary generated.",
            True
        )

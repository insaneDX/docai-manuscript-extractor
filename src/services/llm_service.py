import os
import re
import json
import ast
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from src.config.settings import settings
from src.utils.logger_service import get_logger

load_dotenv()



class LLMService:
    """Thin wrapper around the Groq chat model used for structured extraction."""

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.logger = get_logger("llm_service.py", self.__class__.__name__)

        if not api_key:
            self.logger.error("GROQ_API_KEY not found in environment variables")
            raise ValueError("GROQ_API_KEY not found in environment variables")

        self.llm = ChatGroq(
            model_name=settings.GROQ_MODEL,
            temperature=0,
            api_key=api_key
        )

    def chat(self, prompt: str):
        """Send a prompt to the model and normalize the response into Python data."""
        response = self.llm.invoke(prompt)

        usage = response.response_metadata.get("token_usage", {})
        print("token usage for this request", usage)
        self.logger.info("LLM request completed token_usage=%s", usage)


        print(f"[LLM raw author_block response]\n{response.content}")
        self.logger.info("LLM raw response preview=%s", str(response.content)[:500])

        return self._parse_json_response(response.content)

    def _parse_json_response(self, content: str):
        """Parse JSON-like model output into a dict whenever possible."""
        try:
            if isinstance(content, dict):
                return content

            if isinstance(content, list):
                return self._normalize_parsed_payload(content)

            content = str(content).strip()

            # remove markdown
            content = re.sub(r'^```json?\s*', '', content)
            content = re.sub(r'\s*```$', '', content)

            # Prefer a top-level JSON object when present; otherwise fall back to an array.
            json_str = self._extract_json_payload(content)

            try:
                parsed = json.loads(json_str)
            except json.JSONDecodeError:
                # Some model outputs look like Python literals with single quotes.
                parsed = ast.literal_eval(json_str)

            return self._normalize_parsed_payload(parsed)

        except Exception as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw content: {content[:300]}...")
            self.logger.exception("JSON parsing error: %s", e)
            return {}

    def _normalize_parsed_payload(self, parsed):
        """Coerce alternate model payload shapes into the expected response object."""
        if isinstance(parsed, dict):
            return parsed

        if isinstance(parsed, list):
            for item in parsed:
                if isinstance(item, dict) and "authors" in item:
                    return item

            if parsed and all(isinstance(item, str) for item in parsed):
                return {
                    "authors": parsed,
                    "corresponding_authors": [],
                    "affiliations": [],
                    "institutions": [],
                    "countries": [],
                }

        return {}

    def _extract_json_payload(self, text: str) -> str:
        """Prefer a top-level JSON object before falling back to an array payload."""
        object_start = text.find("{")
        if object_start != -1:
            try:
                return self._extract_balanced_json(text, object_start)
            except ValueError:
                pass

        array_start = text.find("[")
        if array_start != -1:
            return self._extract_balanced_json(text, array_start)

        raise ValueError("No JSON object or array found")

    def _extract_balanced_json(self, text: str, start_index: int) -> str:
        """Return the first balanced JSON object/array starting at the given index."""
        stack = []
        start = None

        for i in range(start_index, len(text)):
            char = text[i]
            if char in "{[":
                if start is None:
                    start = i
                stack.append(char)

            elif char in "}]":
                if stack:
                    stack.pop()
                    if not stack:
                        return text[start:i+1]

        raise ValueError("No complete JSON object found")

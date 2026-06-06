import json
import re
from abc import ABC, abstractmethod

import httpx

from app.core.config import settings
from app.core.enums import AICategory, LeadStatus
from app.models.lead import Lead
from app.schemas.ai import ConversationMessage, QualificationResult


class AIProvider(ABC):
    @abstractmethod
    def qualify(
        self,
        *,
        lead: Lead,
        messages: list[ConversationMessage],
        project_details: dict | None,
    ) -> QualificationResult:
        raise NotImplementedError


class MockAIProvider(AIProvider):
    def qualify(
        self,
        *,
        lead: Lead,
        messages: list[ConversationMessage],
        project_details: dict | None,
    ) -> QualificationResult:
        text = " ".join([lead.budget or "", lead.purchase_timeline or ""] + [m.content for m in messages])
        lowered = text.lower()
        has_budget = bool(lead.budget) or bool(re.search(r"\b(\d+\s*(lakh|lac|cr|crore|million|k))", lowered))
        urgent = any(word in lowered for word in ["immediate", "soon", "1 month", "2 month", "3 month", "ready"])
        medium = any(word in lowered for word in ["6 month", "six", "year", "interested", "exploring"])
        strong = any(word in lowered for word in ["book", "visit", "buy", "finalize", "site"])
        if has_budget and urgent and strong:
            score, category, intent = 88, AICategory.HOT, "strong"
            next_action = "Call immediately and offer a site visit slot."
        elif has_budget or medium or strong:
            score, category, intent = 62, AICategory.WARM, "medium"
            next_action = "Share brochure and schedule a follow-up call."
        else:
            score, category, intent = 28, AICategory.COLD, "low"
            next_action = "Send nurturing content and re-check interest later."
        return QualificationResult(
            score=score,
            category=category,
            budget=lead.budget or _extract_budget(text),
            preferred_location=lead.preferred_location or _extract_location(text),
            purchase_timeline=lead.purchase_timeline or _extract_timeline(text),
            intent_level=intent,
            qualification_reason=f"Mock scoring detected budget={has_budget}, urgency={urgent}, intent={strong}.",
            recommended_next_action=next_action,
            summary=f"{lead.name} is categorized as {category} with {intent} buying intent.",
        )


class OpenAIProvider(AIProvider):
    def qualify(
        self,
        *,
        lead: Lead,
        messages: list[ConversationMessage],
        project_details: dict | None,
    ) -> QualificationResult:
        if not settings.openai_api_key:
            return MockAIProvider().qualify(
                lead=lead, messages=messages, project_details=project_details
            )
        prompt = _qualification_prompt(lead, messages, project_details)
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "Return only strict JSON."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.1,
            },
            timeout=30,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return parse_qualification_json(content, lead, messages, project_details)


class ClaudeProvider(AIProvider):
    def qualify(
        self,
        *,
        lead: Lead,
        messages: list[ConversationMessage],
        project_details: dict | None,
    ) -> QualificationResult:
        if not settings.anthropic_api_key:
            return MockAIProvider().qualify(
                lead=lead, messages=messages, project_details=project_details
            )
        prompt = _qualification_prompt(lead, messages, project_details)
        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": settings.anthropic_api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": "claude-3-5-haiku-latest",
                "max_tokens": 800,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        response.raise_for_status()
        content = response.json()["content"][0]["text"]
        return parse_qualification_json(content, lead, messages, project_details)


def get_ai_provider() -> AIProvider:
    provider = settings.ai_provider.lower()
    if provider == "openai":
        return OpenAIProvider()
    if provider in {"claude", "anthropic"}:
        return ClaudeProvider()
    return MockAIProvider()


def parse_qualification_json(
    content: str,
    lead: Lead,
    messages: list[ConversationMessage],
    project_details: dict | None,
) -> QualificationResult:
    try:
        start = content.index("{")
        end = content.rindex("}") + 1
        return QualificationResult.model_validate(json.loads(content[start:end]))
    except Exception:
        return MockAIProvider().qualify(lead=lead, messages=messages, project_details=project_details)


def apply_qualification(lead: Lead, result: QualificationResult) -> None:
    lead.ai_score = result.score
    lead.ai_category = result.category
    lead.ai_summary = result.summary
    lead.qualification_reason = result.qualification_reason
    lead.budget = result.budget or lead.budget
    lead.preferred_location = result.preferred_location or lead.preferred_location
    lead.purchase_timeline = result.purchase_timeline or lead.purchase_timeline
    lead.status = LeadStatus(result.category.value)


def _qualification_prompt(
    lead: Lead, messages: list[ConversationMessage], project_details: dict | None
) -> str:
    return json.dumps(
        {
            "task": "Qualify this real estate lead using HOT/WARM/COLD rules.",
            "lead": {
                "name": lead.name,
                "phone": lead.phone,
                "budget": lead.budget,
                "preferred_location": lead.preferred_location,
                "purchase_timeline": lead.purchase_timeline,
            },
            "messages": [m.model_dump() for m in messages],
            "project_details": project_details or {},
            "schema": QualificationResult.model_json_schema(),
        }
    )


def _extract_budget(text: str) -> str | None:
    match = re.search(r"(\d+\s*(?:lakh|lac|cr|crore|million|k))", text, re.I)
    return match.group(1) if match else None


def _extract_timeline(text: str) -> str | None:
    match = re.search(r"((?:\d+|one|two|three|six|twelve)\s*months?)", text, re.I)
    return match.group(1) if match else None


def _extract_location(text: str) -> str | None:
    match = re.search(r"(?:in|near|around)\s+([A-Za-z ]{3,40})", text)
    return match.group(1).strip() if match else None


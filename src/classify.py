"""Classify an inbox email + draft a reply if appropriate."""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class TriageResult:
    category: str            # urgent | reply_drafted | archive | spam | newsletter | invoice | meeting_request | other
    suggested_label: str     # Gmail label to apply
    reply_draft: str | None  # if category=reply_drafted
    reasoning: str


PROMPT = """You triage a single email for a small-business owner.

Output STRICT JSON:
{
  "category": "urgent|reply_drafted|archive|spam|newsletter|invoice|meeting_request|other",
  "suggested_label": "string",
  "reply_draft": "string or null (only when category=reply_drafted)",
  "reasoning": "<= 25 words"
}

Rules:
- urgent = needs human attention NOW (system down, angry customer, lawsuit)
- reply_drafted = a reply is straightforward and can be drafted; user
  approves before sending
- archive = informational, no reply needed
- spam = obvious sales pitch from non-known sender
- invoice = bill, receipt, payment notification
- meeting_request = book a time
- Don't draft replies for emotionally-charged messages — escalate to human.
- Don't draft replies that quote prices, make legal claims, or commit to
  contracts.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def triage_email(*, subject: str, sender: str, body: str,
                  business_context: str = "",
                  client: OpenAI | None = None) -> TriageResult:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    user = f"""Subject: {subject}
From: {sender}

{body[:6000]}

## Business context
{business_context or '(generic small business)'}"""

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": user},
        ],
        max_tokens=800, temperature=0.3,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return TriageResult(
        category=str(data.get("category", "other")),
        suggested_label=str(data.get("suggested_label", "Inbox")),
        reply_draft=data.get("reply_draft"),
        reasoning=str(data.get("reasoning", ""))[:200],
    )

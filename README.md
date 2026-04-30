# email-triage

High-volume inbox triage + draft-reply generator for small-business
owners drowning in email. Qwen reads, categorizes, drafts replies.
User approves before send.

## Pricing

- $99/mo per inbox (up to 500 emails/day classified)
- $299/mo (up to 2000/day, multi-inbox, Slack delivery of urgents)
- $999/mo agency tier

## Run

```powershell
cd C:\openclaw-products\email-triage
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

triage one --subject "Customer complaint Order #1042" --from "jane@example.com" \
            --body "Tech showed up 2hr late..."
```

## Roadmap
- [ ] Gmail Watch API integration (real-time)
- [ ] IMAP fallback for non-Gmail
- [ ] Auto-label application
- [ ] Slack daily digest of urgents
- [ ] Per-sender rules ("always reply" / "always archive")
- [ ] Sent-from-this-domain learning loop

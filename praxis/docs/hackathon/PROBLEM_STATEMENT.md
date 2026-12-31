# Problem Statement

AI agents are rapidly moving from text-only chatbots to autonomous systems that execute tools, touch sensitive data, move money, and delegate tasks to other agents. Yet most deployments still rely on **prompt-level instructions** ("please don't delete production tables") rather than **enforceable runtime governance**.

Organizations face three concrete gaps:
1. **Unbounded execution:** Broad tool permissions and missing pre-execution policy checks let compromised or hallucinating agents trigger irreversible side effects.
2. **Unverified human oversight:** Sensitive operations often lack authenticated, single-use, time-bounded approval gates that prevent replay or concurrent race conditions.
3. **Unverifiable accountability:** Plain application logs can be silently edited or omit redacted secrets, failing forensic and regulatory review (e.g., EU AI Act Articles 9, 12, and 14).

PRAXIS solves this with an open-source, self-hostable governance OS that enforces controls at the **execution boundary**—not inside prompts.

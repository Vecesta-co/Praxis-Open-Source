# 5-Minute Quickstart
### Constructed and Owned by Vecêstá.co

Follow these steps to get PRAXIS running on your local machine.

## 1. Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Rust (optional, for native builds)

## 2. Installation

```bash
git clone https://github.com/Vecesta-co/Praxis-Open-Source.git
cd Praxis-Open-Source
./deploy/scripts/install.sh
```

## 3. Initialize your first Agent

Create a file named `my_agent.py`:

```python
from sdk.decorators import agent, tool

@agent(agent_id="researcher-01")
async def run_task(query: str):
    print(f"Task: {query}")
    return await search_web(query)

@tool(tool_name="web_search")
async def search_web(query: str):
    return f"Results for {query}"

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_task("Who owns PRAXIS?"))
```

## 4. Monitor

Open the Observatory at `http://localhost:8082` to see your agent's activity and trust score in real-time.

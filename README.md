# MCP FastAPI Boilerplate (Gemini 2.5 Flash on Vertex AI)

A minimal MCP-style FastAPI server + CLI chat client that enriches responses with local documents and small helper functions. Uses Google Gemini 2.5 Flash via the `google-genai` SDK on Vertex AI.

## Quick start

1) Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Configure environment variables:

```bash
cp .env.example .env
```

Edit `.env` and set `GOOGLE_CLOUD_PROJECT` + `GOOGLE_CLOUD_LOCATION`.

Authenticate with Application Default Credentials:

```bash
gcloud auth application-default login
```

Optionally point to your documents:

- `DOCUMENTS_DIR=/path/to/docs`
- `DOCUMENTS_PATHS=/path/to/a.md,/path/to/b.txt`

3) Run the API:

```bash
uvicorn app.server:app --reload
```

4) Run the CLI chat:

```bash
python -m app.cli
```

## API usage

- `POST /mcp` or `POST /mcp/chat`

```json
{
  "input": "Summarize the onboarding doc",
  "session_id": "demo-session",
  "metadata": {"source": "cli"}
}
```

Response includes model output, documents used, and any enrichment data.

- `GET /mcp/tools` lists function specs.
- `POST /mcp/tools/{tool_name}` invokes a function directly.
- `GET /mcp/documents` lists loaded documents.

## Documents

The server loads documents on startup from:

- `DOCUMENTS_DIR` (recursively loads `.md`/`.txt`/`.csv` by default)
- `DOCUMENTS_PATHS` (comma-separated files)

These are used for naive keyword-based retrieval and included in the prompt as context.

### Sample CSV

This repo ships with `app/data/sample.csv`, which is loaded by default. You can ask the CLI to analyze it:

```
you> Summarize total revenue by product.
```

Example response (shape only):

```
agent> Widget: 6900, Gadget: 8400, Doohickey: 4250. Gadget is highest.
```

You can also ask for region breakdowns or trends across dates.

## Developing functions

Functions are small pieces of logic used to enrich responses. They live in `app/functions.py`.

1) Add a function with the decorator:

```python
from app.functions import register_function

@register_function(
    name="lookup_customer_tier",
    description="Return the customer tier for a given customer id.",
    parameters={
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"}
        },
        "required": ["customer_id"]
    }
)
def lookup_customer_tier(args: dict[str, str]) -> dict[str, str]:
    customer_id = args["customer_id"]
    return {"tier": "gold", "customer_id": customer_id}
```

2) Decide how it is used:

- `auto=True` makes the function run on every request and add its output to the prompt.
- Manual functions can be called via `POST /mcp/tools/{tool_name}`.

3) Keep functions fast and deterministic. If they rely on external services, add timeouts and handle errors.

## Project layout

- `app/server.py`: FastAPI routes
- `app/agent.py`: enrichment + prompt assembly
- `app/documents.py`: document loading and retrieval
- `app/functions.py`: function registry
- `app/cli.py`: interactive terminal chat
- `app/llm.py`: Gemini client wrapper
 - `app/data/sample.csv`: example dataset for chat analysis

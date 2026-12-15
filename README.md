when pulling repo:

sync dependencies
run `uv run pre-commit install`

## Generate answers

Start llama.cpp with Qwen3.5 loaded. The backend calls
`POST /v1/chat/completions` without an API key and requests that Qwen disable
thinking. Set the server's API base URL and model alias in a local `.env` file
in the repo root. Git ignores this file. The defaults are shown below.

```dotenv
LLAMA_CPP_BASE_URL=http://127.0.0.1:8080/v1
LLAMA_CPP_MODEL=Qwen3.5
```

Keep the `/v1` suffix when changing ports. Use the model ID from
`GET /v1/models` if your server requires an exact alias.
With the passage index built, start the local backend:

```powershell
uv run --env-file .env fastapi dev src/backend/main.py
```

Send a question to the generation endpoint:

```powershell
$body = @{ question = 'What is photosynthesis?'; top_k = 5 } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/generate -Method Post -ContentType 'application/json' -Body $body
```

The endpoint sends the question and retrieved passage text to llama.cpp. It returns
an `answer` and the ordered `sources` used as context. A citation such as `[1]`
refers to the first source. `GET /retrieve` works with llama.cpp offline.

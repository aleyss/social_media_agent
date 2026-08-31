# Social Media Content Agent — Local SLM via Ollama

A CrewAI-powered social media content generator that runs **entirely locally** using Ollama. No API keys needed.

## Quick Start

### 1. Install Ollama

Download from [ollama.com/download](https://ollama.com/download) and install it.

### 2. Pull a model

```bash
# Recommended for most machines (3B params, ~2 GB)
ollama pull llama3.2

# Alternatives — pick based on your hardware:
ollama pull phi4-mini          # 3.8B — great at instruction-following
ollama pull gemma3:4b          # 4B — strong reasoning
ollama pull mistral            # 7B — excellent writing quality (needs ~4 GB RAM)
ollama pull llama3.1:8b        # 8B — best quality, needs ~5 GB RAM
```

### 3. Start Ollama server

```bash
ollama serve
```

> Leave this running in a separate terminal.

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Run

```bash
# Default model (llama3.2) and all platforms
python agent.py --topic "The rise of AI agents in 2025"

# Specify a brand
python agent.py --topic "New product launch: CloudSync Pro v3" --brand "CloudSync"

# Use a different model
python agent.py --model "ollama/mistral" --topic "Quantum computing breakthroughs"

# Only certain platforms
python agent.py --topic "Remote work tips" --platforms "twitter,linkedin"
```

## Configuration

| Flag            | Env Variable       | Default                    | Description              |
|-----------------|--------------------|----------------------------|--------------------------|
| `--model`       | `OLLAMA_MODEL`     | `ollama/llama3.2`          | Ollama model to use      |
| `--base-url`    | `OLLAMA_BASE_URL`  | `http://localhost:11434`   | Ollama server address    |
| `--temperature` | —                  | `0.7`                      | Creativity level (0–1)   |
| `--topic`       | —                  | AI in software dev         | Content topic            |
| `--brand`       | —                  | *(empty)*                  | Brand name               |
| `--platforms`   | —                  | `twitter,linkedin,instagram` | Comma-separated list   |

Copy `.env.example` → `.env` to set defaults via environment variables.

## Model Recommendations

| Model              | Size  | RAM Needed | Quality   | Speed  | Best For                    |
|--------------------|-------|------------|-----------|--------|-----------------------------|
| `llama3.2`         | 3B    | ~2 GB      | Good      | Fast   | Quick drafts, low-end HW    |
| `phi4-mini`        | 3.8B  | ~2.5 GB    | Good      | Fast   | Instruction-following tasks |
| `gemma3:4b`        | 4B    | ~3 GB      | Very Good | Medium | Balanced quality/speed      |
| `mistral`          | 7B    | ~4 GB      | Excellent | Medium | Best writing quality (7B)   |
| `llama3.1:8b`      | 8B    | ~5 GB      | Excellent | Slower | Maximum quality             |

## Increasing Context Window

If outputs get truncated, bump the context window:

```bash
ollama run llama3.2
>>> /set parameter num_ctx 32768
>>> /save llama3.2:32k
```

Then use:
```bash
python agent.py --model "ollama/llama3.2:32k" --topic "..."
```

## Architecture

```
User Input (topic, brand, platforms)
        │
        ▼
┌───────────────────────┐
│  Social Media         │   Agent 1: Analyzes topic → strategy
│  Strategist           │   (message, audience, hook, hashtags)
└───────────┬───────────┘
            │ context
            ▼
┌───────────────────────┐
│  Social Media         │   Agent 2: Writes platform-native posts
│  Copywriter           │   (Twitter, LinkedIn, Instagram)
└───────────┬───────────┘
            │
            ▼
     Final Content
```

Both agents use the **same local Ollama model** — no cloud calls.

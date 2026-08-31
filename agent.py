"""
Social Media Content Agent using CrewAI + Ollama (Local SLM).

Generates platform-optimized content (Twitter/X, LinkedIn, Instagram)
from a topic, running entirely on your local machine via Ollama.

Prerequisites:
    1. Install Ollama: https://ollama.com/download
    2. Pull a model:  ollama pull llama3.2
       (or any model you prefer — see README.md for recommendations)
    3. Start the server: ollama serve

Usage:
    python agent.py --topic "The rise of AI agents in 2025"
    python agent.py --topic "New product launch: CloudSync Pro v3" --brand "CloudSync"
    python agent.py --model "ollama/mistral" --topic "Quantum computing breakthroughs"
"""

import argparse
import os

from crewai import Agent, Crew, LLM, Process, Task
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# LLM helpers
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "ollama/llama3.2"
DEFAULT_BASE_URL = "http://localhost:11434"


def build_llm(model: str, base_url: str, temperature: float = 0.7) -> LLM:
    """Create a CrewAI-compatible LLM instance pointing at Ollama."""
    return LLM(
        model=model,
        base_url=base_url,
        temperature=temperature,
    )


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------


def generate_social_content(
    topic: str,
    brand: str,
    platforms: list[str],
    llm: LLM,
) -> str:
    """Build and run the two-agent crew, returning the final content."""

    strategist = Agent(
        role="Social Media Strategist",
        goal=(
            "Analyze the topic and define the key message, target audience, "
            "and tone for each platform"
        ),
        backstory=(
            "Award-winning social media strategist who has grown 50+ brand "
            "accounts to 100k+ followers."
        ),
        llm=llm,
        verbose=False,
    )

    writer = Agent(
        role="Social Media Copywriter",
        goal="Write engaging, platform-optimized content that drives engagement",
        backstory=(
            "Viral content creator with expertise in platform-specific formats, "
            "hashtags, and hooks."
        ),
        llm=llm,
        verbose=False,
    )

    strategy_task = Task(
        description=(
            f'Analyze this topic for social media: "{topic}"\n'
            f"Brand: {brand or 'Not specified'}\n"
            f"Platforms: {', '.join(platforms)}\n"
            "Define: core message, target audience, emotional hook, "
            "5 relevant hashtags."
        ),
        agent=strategist,
        expected_output="Content strategy: message, audience, hook, and hashtags",
    )

    writing_task = Task(
        description=(
            f"Write social media posts for: {', '.join(platforms)}\n"
            f"Topic: {topic}. Brand: {brand or 'General'}.\n\n"
            "For each platform:\n"
            "- Twitter/X: 2 tweet variations (under 280 chars each) + thread opener\n"
            "- LinkedIn: Professional post (150-200 words) with storytelling hook\n"
            "- Instagram: Caption (100-150 words) + 15 hashtags\n\n"
            "Make them platform-native — Twitter punchy, LinkedIn thoughtful, "
            "Instagram visual."
        ),
        agent=writer,
        expected_output="Platform-optimized posts for all requested platforms",
        context=[strategy_task],
    )

    crew = Crew(
        agents=[strategist, writer],
        tasks=[strategy_task, writing_task],
        process=Process.sequential,
        verbose=False,
    )

    return str(crew.kickoff())


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Social Media Content Agent (Ollama)")
    parser.add_argument(
        "--topic",
        default="How AI is transforming software development in 2025",
        help="Content topic",
    )
    parser.add_argument("--brand", default="", help="Brand name (optional)")
    parser.add_argument(
        "--platforms",
        default="twitter,linkedin,instagram",
        help="Comma-separated platforms",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("OLLAMA_MODEL", DEFAULT_MODEL),
        help=f"Ollama model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL),
        help=f"Ollama server URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="LLM temperature (default: 0.7)",
    )
    args = parser.parse_args()

    platforms = [p.strip() for p in args.platforms.split(",")]

    print(f"\n🤖 Model : {args.model}")
    print(f"📱 Platforms : {', '.join(platforms)}")
    print(f"📌 Topic : {args.topic}\n")

    llm = build_llm(args.model, args.base_url, args.temperature)
    content = generate_social_content(args.topic, args.brand, platforms, llm)

    print("=" * 60)
    print("✍️  SOCIAL MEDIA CONTENT")
    print("=" * 60)
    print(content)


if __name__ == "__main__":
    main()

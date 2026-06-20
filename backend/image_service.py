import os
import base64
import logging
import asyncio
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logger = logging.getLogger(__name__)

EMERGENT_LLM_KEY = os.getenv("EMERGENT_LLM_KEY")
MODEL_ID = "gemini-3.1-flash-image-preview"


async def generate_image(prompt: str, session_id: str) -> str | None:
    """Generate an image using Gemini Nano Banana. Returns base64 string."""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message="You are an artist creating dreamy, cozy fantasy game assets."
        )
        chat.with_model("gemini", MODEL_ID).with_params(modalities=["image", "text"])

        msg = UserMessage(text=prompt)
        text, images = await chat.send_message_multimodal_response(msg)

        if images and len(images) > 0:
            return images[0]['data']
        return None
    except Exception as e:
        logger.error(f"Image generation failed: {str(e)[:200]}")
        return None


def get_herb_prompt(herb_name: str, description: str) -> str:
    return (
        f"A dreamy, soft-painted illustration of '{herb_name}' - {description} "
        f"Cozy fantasy art style, soft moonlit colors, magical glow, watercolor texture, "
        f"isolated on a dark midnight blue background, centered composition, "
        f"single magical herb plant with glowing leaves. "
        f"No text, no characters, just the herb. Whimsical and ethereal."
    )


def get_potion_prompt(potion_name: str, description: str) -> str:
    return (
        f"A dreamy, soft-painted illustration of a '{potion_name}' potion bottle - {description} "
        f"Cozy fantasy art style, soft glowing liquid inside an ornate glass bottle, "
        f"magical sparkles, watercolor texture, isolated on a dark midnight blue background, "
        f"centered composition, single bottle. No text, no labels. Whimsical and ethereal."
    )


def get_villager_prompt(villager_name: str, role: str) -> str:
    return (
        f"A dreamy, soft-painted portrait of '{villager_name}', a {role} in a magical apothecary town. "
        f"Cozy fantasy anime-inspired art style, warm gentle expression, soft watercolor texture, "
        f"isolated on a dark midnight blue background, head and shoulders portrait, "
        f"warm lighting like candlelight. No text. Whimsical, kind, and ethereal."
    )

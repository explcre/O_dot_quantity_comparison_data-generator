"""Dot Quantity Comparison Task Prompts."""

import random

PROMPTS = {
    "default": [
        "Which box contains more dots? Count them and highlight the winner.",
        "Compare the number of dots in box A and box B. Highlight the box with more dots.",
        "Count the dots in each box and determine which one has the larger quantity.",
    ],
}

def get_prompt(task_type: str = "default") -> str:
    prompts = PROMPTS.get(task_type, PROMPTS["default"])
    return random.choice(prompts)

def get_all_prompts(task_type: str = "default") -> list[str]:
    return PROMPTS.get(task_type, PROMPTS["default"])

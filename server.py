import os
from openai import OpenAI
from persona import SYSTEM_INSTRUCTIONS
from actions import action_schemas, dispatch_actions
from theme import THEME_CSS, THEME_JS, PROMPT_STARTERS
from dotenv import load_dotenv
import gradio as gr

load_dotenv(override=True)

MODEL_NAME = "openai/gpt-6.1-terra"

openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

openai = OpenAI(api_key=openrouter_api_key, base_url=OPENROUTER_BASE_URL)

system = [{"role": "system", "content": SYSTEM_INSTRUCTIONS}]


def respond_to_visitor(message, history):
    messages = system + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=action_schemas)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = dispatch_actions(tool_calls)
        messages.append(message)
        messages.extend(results)
        response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=action_schemas)
    return response.choices[0].message.content


if __name__ == "__main__":
    gr.ChatInterface(
        respond_to_visitor,
        examples=PROMPT_STARTERS,
        cache_examples=False,
        title="Digital Twin",
        description="Talk to my AI twin about my career",
        chatbot=gr.Chatbot(show_label=False),
    ).launch(css=THEME_CSS, js=THEME_JS, theme=gr.themes.Base())

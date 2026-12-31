import json
import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")

pushover_url = "https://api.pushover.net/1/messages.json"


def send_alert(message):
    requests.post(
        pushover_url,
        data={
            "token": pushover_token,
            "user": pushover_user,
            "message": message,
        },
    )


def save_contact_info(email, name="Name not provided", notes="not provided"):
    send_alert(f"Recording interest from {name} with email {email} and notes {notes}")
    return "OK"


def log_unanswered_query(question):
    send_alert(f"Recording {question} asked that I couldn't answer")
    return "OK"


save_contact_info_schema = {
    "name": "save_contact_info",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name": {"type": "string", "description": "The user's name, if they provided it"},
            "notes": {
                "type": "string",
                "description": "Any additional info about the conversation that's worth recording to give context",
            },
        },
        "required": ["email"],
        "additionalProperties": False,
    },
}

log_unanswered_query_schema = {
    "name": "log_unanswered_query",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "parameters": {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "The question that couldn't be answered"},
        },
        "required": ["question"],
        "additionalProperties": False,
    },
}

action_schemas = [
    {"type": "function", "function": save_contact_info_schema},
    {"type": "function", "function": log_unanswered_query_schema},
]

action_registry = {
    "save_contact_info": save_contact_info,
    "log_unanswered_query": log_unanswered_query,
}


def dispatch_actions(tool_calls):
    results = []
    for tool_call in tool_calls:
        action_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"Action called: {action_name}", flush=True)
        action = action_registry.get(action_name)
        result = action(**arguments) if action else "Unknown action: " + action_name
        results.append(
            {"role": "tool", "content": json.dumps(result), "tool_call_id": tool_call.id}
        )
    return results

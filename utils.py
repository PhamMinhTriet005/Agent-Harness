from openai import AsyncOpenAI
import os
from tool import *
import json
from dotenv import load_dotenv
load_dotenv(override=True)

model = "chatgpt"
modelConfig = MODEL[model]

client = AsyncOpenAI(api_key=modelConfig.api_key,
                    base_url=modelConfig.base_url
                    )


def check_env_vars():
    required_vars = [
        "OPENAI_API_KEY",
        "OPENAI_API_BASE",
        "GPT_MODEL",
        "ANTHROPIC_API_BASE",
        "ANTHROPIC_API_KEY",
        "CLAUDE_MODEL",
        "GOOGLE_API_BASE",
        "GOOGLE_API_KEY",
        "GEMINI_MODEL"
    ]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Missing required environment variables: {', '.join(missing_vars)}")

async def resolve_tool(name: str, args: dict):
    if name in TOOLS:
        return TOOLS[name](**args)
    result =  await mcp_session[name].call_tool(name,args)
    return result.content
async def chat(user_input:str) -> str: 
    messages = [
            
            {"role": "system", "content": SYSTEM_PROMPT.format(memory=load_memory())},
            {"role": "user", "content": user_input},
        ]
    while True:
        response = await client.chat.completions.create(
            messages=messages,
            model = modelConfig.model,
            tools= TOOLS_DESCRIPTION
            )
        message = response.choices[0].message
        if not message.tool_calls: 
            return message.content
        messages.append(message)
        for call in message.tool_calls:
            args =  json.loads(call.function.arguments or "{}")
            print("\033[92m {}\033[00m".format(f"Calling tool: {call.function.name} ({args})"))
            result = await resolve_tool(call.function.name, args)
            print(result)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})

def handle_command(line: str) -> bool:
    global model
    global modelConfig
    global client
    if not line.startswith("/"):
        return False
    cmd,_, args = line.partition(" ")
    if cmd == "/models":
        for name,config in MODEL.items():
            marker = "*" if name == model else " "
            print(f"{marker} {name}: {config.model}  {config.base_url}")
        return True
    elif cmd == "/model":
        if args in MODEL:
            model = args
            modelConfig = MODEL[model]
            client = AsyncOpenAI(api_key=MODEL[model].api_key,
                    base_url=MODEL[model].base_url)
            print(f"Switched to model: {model}  {MODEL[model].model}")
        else:
            print(f"Unknown model: {args}. Available models: {', '.join(MODEL.keys())}")
        return True
    elif cmd == "/tools":
        for tool in TOOLS_DESCRIPTION:
            fn = tool["function"]
            origin = "[LOCAL]" if fn["name"] in TOOLS else "[MCP]"
            print(f"{origin} {fn['name']}: {fn['description']}")
        return True
    elif cmd == "/memory":
        print(load_memory())
        return True

            

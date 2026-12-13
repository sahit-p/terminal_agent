import argparse
import os
import sys
import json

from dotenv import load_dotenv
from pathlib import Path
from openai import OpenAI

load_dotenv()

# CodeCrafters sets OPENROUTER_API_KEY and OPENROUTER_BASE_URL when it runs your tests.
# To run your program locally, set OPENROUTER_API_KEY to your own OpenRouter key.
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

# CodeCrafters sets OPENROUTER_MODEL to anthropic/claude-haiku-4.5 when it runs your tests. Locally, you can set it to any model.
MODEL = os.getenv("OPENROUTER_MODEL", default="anthropic/claude-haiku-4.5")

def read_file(file_path: str) -> str:
    file_content = Path(file_path).read_text(encoding="utf-8")
    return file_content

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    tools = []

    read_file_tool = {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read and return the contents of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path of file to be read."
                    }
                },
                "required": ["file_path"]
            }
        }
    }

    tools.append(read_file_tool)

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. CodeCrafters sets it when you run `codecrafters test` or `codecrafters submit`. To run your program directly, set it to your own OpenRouter key.")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    chat = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": args.p}],
        tools=tools,
    )

    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    tool_calls = chat.choices[0].message.tool_calls
    if tool_calls:
        if tool_calls[0].function.name == "read_file":
            file_path = json.loads(tool_calls[0].function.arguments)["file_path"]
            file_content = read_file(file_path)
            print(file_content)
    else:
        print(chat.choices[0].message.content)

if __name__ == "__main__":
    main()

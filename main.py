import json
import subprocess
from dataclasses import dataclass
from typing import Callable, Any

import openai
from openai.types.chat import ChatCompletion, ChatCompletionMessage


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, str]
    func: Callable

    def to_payload(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        name: {"type": "string", "description": description}
                        for name, description in self.parameters.items()
                    },
                    "required": list(self.parameters),
                }
            }
        }


class Agent:
    def __init__(self, client: openai.OpenAI, model: str, system_prompt: str = "", tools: list[Tool] | None = None):
        self.client = client
        self.model = model
        self.system_prompt = system_prompt
        self.tools = {tool.name: tool for tool in tools} if tools else {}

    def run(self):
        conversation = [{"role": "system", "content": self.system_prompt}]
        read_user_input = True
        while True:
            if read_user_input:
                user_input = input("\033[94mYou\033[0m: ")
                conversation.append({"role": "user", "content": user_input})

            llm_output = self.run_inference(conversation)

            assistant_message = {
                "role": "assistant",
                "content": llm_output.content,
            }

            if llm_output.tool_calls:
                assistant_message["tool_calls"] = [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in llm_output.tool_calls
                ]

            conversation.append(assistant_message)

            if hasattr(llm_output, "reasoning") and llm_output.reasoning:
                print("\033[93mLLM Reasoning\033[0m: " + llm_output.reasoning)

            if llm_output.content:
                print("\033[94mLLM\033[0m: " + llm_output.content)

            if llm_output.tool_calls:
                for tool_call in llm_output.tool_calls:
                    tool_name, tool_args = tool_call.function.name, json.loads(tool_call.function.arguments)
                    tool_func = self.tools[tool_name].func

                    print(f"\033[92mTool Call\033[0m: {self.pretty_print_tool_call(tool_name, tool_args)}")
                    try:
                        tool_result = {"output": tool_func(**tool_args)}
                        print(f"\033[92mTool result\033[0m: {tool_result}")
                    except Exception as e:
                        tool_result = {"error": str(e)}
                        print(f"\033[91mTool result\033[0m: {tool_result}")

                    conversation.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_result)
                    })
                read_user_input = False

            else:
                read_user_input = True

    def run_inference(self, messages: list[dict]) -> ChatCompletionMessage:
        # print(f"CONTEXT WINDOW = {messages}")
        response: ChatCompletion = self.client.chat.completions.create(
            messages=messages,
            model=self.model,
            tools=[tool.to_payload() for tool in self.tools.values()],
        )
        # print(f"RESPONSE = {response}")
        message = response.choices[0].message
        return message

    @staticmethod
    def pretty_print_tool_call(tool_name: str, tool_args: dict[str, Any]) -> str:
        args = ", ".join(f"{k}={repr(v)}" for k, v in tool_args.items())
        return f"{tool_name}({args})"


def main():
    client = openai.OpenAI(base_url="http://127.0.0.1:11434/v1/", api_key="toto")

    # Multiply 432432432 and 64645564
    # model = "mistral:latest"
    model = "qwen2:7b"
    # model = "qwen3:8b"
    # model = "gpt-oss:20b"

    system_prompt = (
        "You are a general purpose assistant that answers my questions. "
        "I'm providing you with tools. Always use those tools if relevant before answering questions."
        "If you use a tool, shut up and wait for the tool result before answering."
    )

    tools = [
        Tool(
            name="bc",
            description="bc UNIX calculator",
            parameters={
                "expression": "Expression to compute",
            },
            func=lambda expression: subprocess.run("bc", input=expression, text=True, capture_output=True, check=True).stdout.strip(),
        ),
    ]

    agent = Agent(client, model, system_prompt, tools)
    agent.run()


if __name__ == "__main__":
    main()

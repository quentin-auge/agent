import json
from typing import Any

import openai
from openai.types.chat import ChatCompletion, ChatCompletionMessage

from tools import Tool, bc_tool, cwd_tool, list_files_tool, read_file_tool, edit_file_tool, mkdir_tool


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
                print()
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

            # if hasattr(llm_output, "reasoning") and llm_output.reasoning:
            #     print("\033[93mLLM Reasoning\033[0m: " + llm_output.reasoning, end="\n\n")

            if llm_output.content:
                print("\033[94mLLM\033[0m: " + llm_output.content, end="\n\n")

            if llm_output.tool_calls:
                for tool_call in llm_output.tool_calls:
                    tool_name, tool_args = tool_call.function.name, json.loads(tool_call.function.arguments)
                    tool_func = self.tools[tool_name].func

                    print(f"\033[92mTool Call\033[0m: {self.pretty_print_tool_call(tool_name, tool_args)}")
                    try:
                        tool_result = {"output": tool_func(**tool_args)}
                        if tool_name == "edit_file":
                            print(tool_result["output"], end="\n\n")
                        else:
                            print(f"\033[92mTool result\033[0m: {tool_result}", end="\n\n")
                    except Exception as e:
                        tool_result = {"error": str(e)}
                        print(f"\033[91mTool result\033[0m: {tool_result}", end="\n\n")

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
            tools=[self.tool_to_payload(tool) for tool in self.tools.values()],
        )
        # print(f"RESPONSE = {response}")
        message = response.choices[0].message
        return message

    @classmethod
    def tool_to_payload(cls, tool: Tool) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        name: {"type": "string", "description": description}
                        for name, description in tool.parameters.items()
                    },
                    "required": list(tool.parameters),
                }
            }
        }

    @staticmethod
    def pretty_print_tool_call(tool_name: str, tool_args: dict[str, Any]) -> str:
        args = ", ".join(f"{k}={repr(v)}" for k, v in tool_args.items())
        return f"{tool_name}({args})"


def main():
    client = openai.OpenAI(base_url="http://127.0.0.1:11434/v1/", api_key="toto")

    # mkdir ollama && curl -fsSL https://ollama.com/download/ollama-linux-amd64.tgz | tar -xzvf - -C ollama/
    # OLLAMA_HOST=0.0.0.0:11434 ./ollama/bin/ollama serve
    # ollama pull gpt-oss:20b
    # client = openai.OpenAI(base_url="http://mozart-qauge-default.service.fr4.consul.prod.crto.in:11434/v1/", api_key="toto")

    # model = "mistral:latest"
    # model = "qwen2:7b"
    # model = "qwen3:8b"
    model = "gpt-oss:20b"

    system_prompt = (
        "You are a general purpose assistant that answers my questions. "
        "I'm providing you with tools. Always use those tools if relevant before answering questions."
        "If you use a tool, shut up and wait for the tool result before answering."
    )

    tools = [bc_tool, cwd_tool, list_files_tool, read_file_tool, edit_file_tool, mkdir_tool]

    agent = Agent(client, model, system_prompt, tools)
    agent.run()


if __name__ == "__main__":
    # Multiply 432432432 and 64645564

    # Create a fizzbuzz directory and put a fizzbuzz implementation in it, 10 iterations, in 6 different languages, the ones you like
    # Now replace Fizz by Hello, Buzz by World, FizzBuzz by HelloWorld in all 6 implementations
    # Turn all implementations of fizzbuzz (look for them from current directory) to 1234 iterations

    main()

from typing import Callable

import openai
from openai.types.chat import ChatCompletion


class Agent:
    def __init__(self, client: openai.OpenAI, get_user_message: Callable[[], tuple[str, bool]]):
        self.client = client
        self.get_user_message = get_user_message

    def run(self):
        conversation = []
        while True:
            print("\033[94mYou\033[0m: ", end="")
            user_input, ok = self.get_user_message()
            if not ok:
                break

            user_message = {"role": "user", "content": user_input}
            conversation.append(user_message)

            llm_output = self.run_inference(conversation)
            print("\033[94mAgent\033[0m: " + llm_output)

            llm_message = {"role": "assistant", "content": llm_output}
            conversation.append(llm_message)


    def run_inference(self, messages: list[dict]) -> str:
        response: ChatCompletion = self.client.chat.completions.create(messages=messages, model="mistral")
        message = response.choices[0].message.content
        return message


def main():
    client = openai.OpenAI(base_url="http://127.0.0.1:11434/v1/", api_key="toto")

    def get_user_message() -> tuple[str, bool]:
        user_input = input()
        return user_input, bool(user_input)

    agent = Agent(client, get_user_message)
    agent.run()


if __name__ == "__main__":
    main()

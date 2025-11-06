import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import MAX_COUNT
from functions.call_function import call_function, available_functions
from prompts import system_prompt


def main():
    load_dotenv()

    is_verbose = ("--verbose" in sys.argv)
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = " ".join(args)
    if is_verbose:
        print(f"User Prompt: {user_prompt}\n")
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]

    count = 0
    while True:
        count += 1
        if count > MAX_COUNT:
            print(f"Maximum iterations ({MAX_COUNT}) reached.")
            sys.exit(1)
        try:
            finished = query_ai(client, messages, is_verbose)
            if finished:
                print("Final response:")
                print(finished)
                break
        except Exception as e:
            print(f"Error in query_ai: {e}")



def query_ai(client, messages, is_verbose):
    response = client.models.generate_content(
        model='gemini-2.0-flash-001',
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt
        ),
    )
    if is_verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    if response.candidates:
        for cand in response.candidates:
            function_call_content = cand.content
            messages.append(function_call_content)
    if not response.function_calls:
        return response.text
    function_responses = []
    for function_call_part in response.function_calls:
        function_call_result = call_function(function_call_part, is_verbose)
        if not function_call_result.parts or not function_call_result.parts[0].function_response:
            raise Exception("empty function call result")
        if is_verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_responses.append(function_call_result.parts[0])
    if not function_responses:
        raise Exception("no function responses generated, exiting.")
    messages.append(types.Content(role="user", parts=function_responses))


if __name__ == "__main__":
    main()

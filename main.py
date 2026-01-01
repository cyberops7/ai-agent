import argparse
import os
import sys
from dotenv import load_dotenv

from google import genai
from google.genai import types

import prompts
from config import MAX_ITERATIONS
from functions.call_function import available_functions, call_function


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("no API key found")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(MAX_ITERATIONS):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=prompts.system_prompt,
                tools=[available_functions],
            ),
        )
        if not response.usage_metadata:
            raise RuntimeError("Got bad response from Gemini")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if not response.function_calls:
            print(response.text)
            return
        else:
            if response.candidates:
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)
            
            function_results: list[types.Part] = []
            for function_call in response.function_calls:
                if args.verbose:
                    print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result = call_function(function_call, debug=args.verbose)

                if not function_call_result.parts:
                    raise Exception("Function call returned empty parts")

                if not function_call_result.parts[0].function_response:
                    raise Exception("Function response empty")

                if not function_call_result.parts[0].function_response.response:
                    raise Exception("FunctionResponse object's response is empty")

                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
    print(f"AI failed to reach success after {MAX_ITERATIONS}")
    sys.exit(1)

if __name__ == "__main__":
    main()

import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

def main() -> None:
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to your environment or a .env file."
        )

    client = genai.Client(api_key=api_key)
    model_name = "gemini-2.5-flash"

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    # Iterate: model -> (optional) tool calls -> model ... until we have a final text response.
    # Keep a hard cap so the agent can't spin forever.
    for i in range(20):
        response = client.models.generate_content(
            model=model_name,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )

        # Verify usage metadata is present
        if getattr(response, "usage_metadata", None) is None:
            raise RuntimeError(
                "response.usage_metadata is None — API request may have failed.\n"
                "Check your API key, network, or the response object: {}".format(
                    response
                )
            )

        if args.verbose:
            if i == 0:
                print("User prompt:", args.user_prompt)
            print(
                f"[iter {i + 1}] prompt tokens: {response.usage_metadata.prompt_token_count} | "
                f"response tokens: {response.usage_metadata.candidates_token_count}"
            )

        # Always preserve the model's messages in the conversation history (including tool calls).
        candidates = getattr(response, "candidates", None) or []
        for candidate in candidates:
            if getattr(candidate, "content", None) is not None:
                messages.append(candidate.content)

        function_calls = getattr(response, "function_calls", None)
        if function_calls:
            function_responses: list[types.Part] = []
            for function_call in function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)

                # Validate the function call result payload structure.
                if not getattr(function_call_result, "parts", None):
                    raise RuntimeError(
                        "call_function returned a Content with an empty .parts list"
                    )

                function_response = getattr(
                    function_call_result.parts[0], "function_response", None
                )
                if function_response is None:
                    raise RuntimeError(
                        "call_function returned a Part with .function_response=None"
                    )

                if getattr(function_response, "response", None) is None:
                    raise RuntimeError(
                        "call_function returned a FunctionResponse with .response=None"
                    )

                # Store the tool response Part; we'll attach these to the next model call.
                function_responses.append(function_call_result.parts[0])

                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

            # Attach tool results back into the conversation for the next model call.
            messages.append(types.Content(role="user", parts=function_responses))

            # Continue the loop; the next iteration sends tool outputs back to the model.
            continue

        # No tool calls: we have a final response.
        print(response.text)
        return

    print(
        "Error: model loop exceeded 20 iterations without producing a final response.",
        file=sys.stderr,
    )
    raise SystemExit(1)


if __name__ == "__main__":
    main()

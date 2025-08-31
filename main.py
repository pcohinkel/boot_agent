import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import sys

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file

from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file
import json

verbose_flag = False

if len(sys.argv) > 1:
    user_prompt = sys.argv[1]

if "--verbose" in sys.argv:
    verbose_flag = True

messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
]

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

function_dict = {"get_files_info":get_files_info,
                "get_file_content":get_file_content,
                "write_file":write_file,
                "run_python_file":run_python_file}

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

Please make any of the function calls you need to answer the question or solve the problem. When you are sure you have an answer please respond with an explanation starting with the string 'Final response:'
"""

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    if function_call_part.name not in function_dict:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    function_result = function_dict[function_call_part.name]("./calculator",**function_call_part.args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": function_result},
            )
        ],
    )

def main():
    for i in range(20):
        response = client.models.generate_content(model='gemini-2.0-flash-001', contents=messages, config=config)
        for candidate in response.candidates:
            messages.append(candidate.content)
        if response.text.startswith("Final response:"):
            break
        function_calls = response.function_calls
        for function_call_part in function_calls:
            function_call_result = call_function(function_call_part, verbose_flag)
            try:
                if verbose_flag:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                messages.append(function_call_result)
            except:
                raise Exception("The call_function parts[0] response is busted!")
        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        if verbose_flag:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")
    print(response.text)



if __name__ == "__main__":
    main()

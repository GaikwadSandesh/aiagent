from google.genai import types

from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ],
)


def call_function(function_call, verbose=False):
    """Dispatch an LLM function call to the corresponding local function.

    Args:
        function_call: A `types.FunctionCall` object.
        verbose: If True, print the function name + args; otherwise print just the name.

    Returns:
        A `types.Content` tool message with a function response payload.
    """

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = function_call.name or ""
    if verbose:
        print(f"Calling function: {function_name}({function_call.args})")
    else:
        print(f" - Calling function: {function_name}")

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = "./calculator"

    # Some tool schemas intentionally omit optional params (e.g. get_files_info's
    # `directory`). Provide safe defaults so dispatch doesn't crash.
    if function_name == "get_files_info" and "directory" not in args:
        args["directory"] = "."

    try:
        result = function_map[function_name](**args)
    except Exception as e:
        result = f"Error: {e}"

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result},
            )
        ],
    )

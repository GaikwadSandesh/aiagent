import os
from google.genai import types

def get_files_info(working_directory, directory):
    """List files within `directory` (relative to `working_directory`).

    Returns:
        - On success: a newline-delimited string of entries, each formatted as:
          "  - NAME: file_size=NUM bytes, is_dir=True|False"
        - On failure: an error string prefixed with "Error:".
    """

    try:
        # Get the absolute path of the working directory.
        working_dir_abs = os.path.abspath(working_directory)

        # Construct the full path to the target directory.
        # Normalize to collapse things like ".." and ".".
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        # Validate that the target directory is inside the working directory.
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return (
                f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
            )

        if not os.path.exists(target_dir):
            return f'Error: Directory "{directory}" does not exist'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        items = sorted(os.listdir(target_dir))

        lines: list[str] = []
        for name in items:
            full_path = os.path.join(target_dir, name)
            stat = os.stat(full_path)
            is_dir = os.path.isdir(full_path)
            lines.append(f"  - {name}: file_size={stat.st_size} bytes, is_dir={is_dir}")

        return "\n".join(lines)

    except Exception as e:
        # Catch any stdlib errors (OSError, ValueError from commonpath, etc.).
        return f"Error: {e}"
    

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

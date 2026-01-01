import os

from google.genai import types

from config import MAX_CHARS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieve the specified file relative to the working directory, return the file content up to a configurable MAX_CHARS parameter (currently set to 10000)",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path and name, relative to the working directory (default is the working directory itself)",
            ),
            "debug": types.Schema(
                type=types.Type.BOOLEAN,
                description="Optional - enable debug logging for the function",
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory: str, file_path: str, debug: bool = False) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))

    if debug:
        print(f"working_dir_abs: {working_dir_abs}")
        print(f"file_path_abs: {file_path_abs}")

    if not os.path.isfile(file_path_abs):
        msg = f"Error: File not found or is not a regular file: {file_path}"
        if debug:
            print(msg)
        return msg

    if not os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs:
        msg = f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if debug:
            print(msg)
        return msg

    with open(file_path_abs, "r") as f:
        content = f.read(MAX_CHARS)

        if f.read(1):
            content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

    if debug:
        print(content)
    return content

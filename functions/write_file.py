import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write (not append) the provided content to the provided file relative to the working directory, returning a success message including the number of characters written",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path and name to write to, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write (not append) to the file",
            ),
            "debug": types.Schema(
                type=types.Type.BOOLEAN,
                description="Optional - enable debug logging for the function",
            ),
        },
        required=["file_path", "content"],
    ),
)


def write_file(working_directory: str, file_path: str, content: str, debug: bool = False) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))

    if debug:
        print(f"working_dir_abs: {working_dir_abs}")
        print(f"file_path_abs: {file_path_abs}")

    if os.path.isdir(file_path_abs):
        msg = f'Error: Cannot write to "{file_path}" as it is a directory'
        if debug:
            print(msg)
        return msg

    if not os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs:
        msg = f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if debug:
            print(msg)
        return msg

    os.makedirs(os.path.dirname(file_path_abs), exist_ok=True)

    with open(file_path_abs, "w") as f:
        f.write(content)

    msg = f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    if debug:
        print(msg)
    return msg

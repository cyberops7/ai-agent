import os

from google.genai import types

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
            "debug": types.Schema(
                type=types.Type.BOOLEAN,
                description="Optional - enable debug logging for the function",
            ),
        },
        required=["directory"],
    ),
)


def get_files_info(working_directory: str, directory: str = ".", debug: bool = False) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_dir_abs = os.path.normpath(os.path.join(working_dir_abs, directory))

    if debug:
        print(f"working_dir_abs: {working_dir_abs}")
        print(f"target_dir_abs: {target_dir_abs}")

    if not os.path.isdir(target_dir_abs):
        msg = f'Error: "{target_dir_abs}" is not a directory'
        if debug:
            print(msg)
        return msg

    if not os.path.commonpath([working_dir_abs, target_dir_abs]) == working_dir_abs:
        msg = f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if debug:
            print(msg)
        return msg

    dir_contents: list[str] = []
    for item in sorted(os.listdir(target_dir_abs)):
        # - README.md: file_size=1032 bytes, is_dir=False
        dir_contents.append(
            f" - {item}: file_size={os.path.getsize(os.path.join(target_dir_abs, item))}, is_dir={os.path.isdir(os.path.join(target_dir_abs, item))}"
        )

    contents = "\n".join(dir_contents)
    if debug:
        print(contents)
    return contents

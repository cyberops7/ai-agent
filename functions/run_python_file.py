import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run the provided Python file relative to the working directory, returning a success message including the STDIN and STDOUT",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path and name to run, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional - additional arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
            "debug": types.Schema(
                type=types.Type.BOOLEAN,
                description="Optional - enable debug logging for the function",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory: str, file_path: str, args: list[str] = [], debug: bool = False):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))

        if debug:
            print(f"working_dir_abs: {working_dir_abs}")
            print(f"file_path_abs: {file_path_abs}")

        if not os.path.isfile(file_path_abs):
            msg = f'Error: "{file_path}" does not exist or is not a regular file'
            if debug:
                print(msg)
            return msg

        if not os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs:
            msg = f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            if debug:
                print(msg)
            return msg

        if not os.path.splitext(file_path)[1] == ".py":
            msg = f'Error: "{file_path}" is not a Python file'
            if debug:
                print(msg)
            return msg

        command: list[str] = ["python", file_path_abs]
        if args:
            command.extend(args)

        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            text=True,
            timeout=30,
            capture_output=True,
        )

        output = f"Ran {' '.join(command)}"
        if result.returncode != 0:
            output += f"\nProcess exited with code {result.returncode}"
        elif not result.stdout and not result.stderr:
            output += "\nNo output produced"
        else:
            output += f"\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}"

    except Exception as e:
        output = f"Error: executing Python file: {e}"

    if debug:
        print(output)
    return output

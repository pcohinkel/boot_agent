import os
import subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs python given a proper file path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the Python script to run, relative to the working directory.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    full_path = os.path.join(working_directory, file_path)
    absolute_full_path = os.path.abspath(full_path)
    absolute_working_directory = os.path.abspath(working_directory)
    if not absolute_full_path.startswith(absolute_working_directory):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(absolute_full_path):
        return f'Error: File "{file_path}" not found.'
    if not absolute_full_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    try:
        cmd = ["python", absolute_full_path]
        cmd.extend(args)
        completed_process = subprocess.run(cmd,capture_output=True,timeout=30,check=True,text=True)
        output = completed_process.stdout
        error = completed_process.stderr
        if len(output) == 0 and len(error) == 0:
            return "No output produced."
        output_message = f"STDOUT: {output}\nSTDERR: {error}\n"
        if completed_process.returncode != 0:
            output_message+=f"Process exited with code {completed_process.returncode}"
        return output_message
    except Exception as e:
        return f"Error: executing Python file: {e}"

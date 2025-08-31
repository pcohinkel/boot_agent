import os
from google import genai
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    full_path = os.path.join(working_directory, directory)
    absolute_full_path = os.path.abspath(full_path)
    absolute_working_directory = os.path.abspath(working_directory)
    if not absolute_full_path.startswith(absolute_working_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(absolute_full_path):
        return f'Error: "{directory}" is not a directory'
    try:
        dir_list = os.listdir(absolute_full_path)
        str_list = []
        for in_file in dir_list:
            file = os.path.join(absolute_full_path,in_file)
            file_size = os.path.getsize(file)
            is_dir = not os.path.isfile(file)
            file_data = f"- {in_file}: file_size={file_size}, is_dir={is_dir}"
            str_list.append(file_data)
        combined_str = "\n".join(str_list)
        return combined_str
    except Exception as e:
        return f"Error listing files: {e}"

import ast

from codeguard.tools.file_tools import list_files, read_file


def extract_symbols(code: str) -> list[dict]:
    tree = ast.parse(code)
    result = []

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):
            symbol_type = "function"

        elif isinstance(node, ast.AsyncFunctionDef):
            symbol_type = "async_function"

        elif isinstance(node, ast.ClassDef):
            symbol_type = "class"

        else:
            continue

        result.append({
            "name": node.name,
            "type": symbol_type,
            "start_line": node.lineno,
            "end_line": node.end_lineno
        })

    return sorted(result, key=lambda x: x["start_line"])

def find_symbol(project_path: str, symbol_name: str) -> list[dict]:
    result = []
    files = list_files(project_path)

    for file in files:
        file_data = read_file(project_path, file)
        code = file_data["content"]

        try:
            symbols = extract_symbols(code)
        except SyntaxError:
            continue

        lines = code.splitlines()

        for symbol in symbols:
            if symbol["name"] != symbol_name:
                continue

            start = symbol["start_line"]
            end = symbol["end_line"]

            content = "\n".join(lines[start - 1:end])

            result.append({
                "name": symbol["name"],
                "type": symbol["type"],
                "file_path": file,
                "start_line": start,
                "end_line": end,
                "content": content
            })

    return result    
    


if __name__ == "__main__":
    for symbol in find_symbol(".", "read_file"):
        print(symbol)
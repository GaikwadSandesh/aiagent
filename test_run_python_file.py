from functions.run_python_file import run_python_file


def _print_case(working_directory: str, file_path: str, args=None) -> None:
    if args is None:
        print(f'run_python_file("{working_directory}", "{file_path}")')
    else:
        print(f'run_python_file("{working_directory}", "{file_path}", {args})')

    result = run_python_file(working_directory, file_path, args)
    print(result)
    print()


if __name__ == "__main__":
    _print_case("calculator", "main.py")
    _print_case("calculator", "main.py", ["3 + 5"])
    _print_case("calculator", "tests.py")
    _print_case("calculator", "../main.py")
    _print_case("calculator", "nonexistent.py")
    _print_case("calculator", "lorem.txt")


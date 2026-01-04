from functions.write_file import write_file


def _print_case(working_directory: str, file_path: str, content: str) -> None:
    print(f'write_file("{working_directory}", "{file_path}", "{content}")')
    result = write_file(working_directory, file_path, content)
    print(result)
    print()


if __name__ == "__main__":
    _print_case("calculator", "lorem.txt", "wait, this isn't lorem ipsum")
    _print_case("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet")
    _print_case("calculator", "/tmp/temp.txt", "this should not be allowed")


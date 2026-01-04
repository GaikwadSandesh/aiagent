import os

from config import MAX_CHARS
from functions.get_file_content import get_file_content


def _print_case(working_directory: str, file_path: str, label: str) -> None:
    print(f'get_file_content("{working_directory}", "{file_path}"):')
    print(label)

    result = get_file_content(working_directory, file_path)
    if isinstance(result, str) and result.startswith("Error:"):
        print(f"    {result}")
    else:
        print(result)
    print()


def _test_lorem_truncation() -> None:
    file_path = "lorem.txt"

    # Ensure lorem.txt is large enough to verify truncation, regardless of any
    # previous tests that may have overwritten it.
    lorem_line = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor "
        "incididunt ut labore et dolore magna aliqua.\n"
    )
    large_lorem = lorem_line * 300
    os.makedirs("calculator", exist_ok=True)
    with open(os.path.join("calculator", file_path), "w", encoding="utf-8") as f:
        f.write(large_lorem)

    content = get_file_content("calculator", file_path)

    print(f'get_file_content("calculator", "{file_path}"):')
    print("Truncation test for lorem.txt:")

    if isinstance(content, str) and content.startswith("Error:"):
        print(f"    {content}")
        print()
        return

    truncation_msg = f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    is_truncated = content.endswith(truncation_msg)

    print(f"  - content_length={len(content)}")
    print(f"  - ends_with_truncation_message={is_truncated}")
    print(f"  - tail={content[-min(120, len(content)):]}")
    print()


if __name__ == "__main__":
    _test_lorem_truncation()
    _print_case("calculator", "main.py", "Result for main.py:")
    _print_case("calculator", "pkg/calculator.py", "Result for pkg/calculator.py:")
    _print_case("calculator", "/bin/cat", "Result for /bin/cat:")
    _print_case(
        "calculator",
        "pkg/does_not_exist.py",
        "Result for pkg/does_not_exist.py:",
    )

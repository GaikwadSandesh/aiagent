from functions.get_files_info import get_files_info


def _print_case(working_directory: str, directory: str, label: str) -> None:
    print(f'get_files_info("{working_directory}", "{directory}"):')
    print(label)

    result = get_files_info(working_directory, directory)
    if isinstance(result, str) and result.startswith("Error:"):
        print(f"    {result}")
    else:
        # get_files_info returns a newline-delimited string on success
        print(result)
    print()


if __name__ == "__main__":
    _print_case("calculator", ".", "Result for current directory:")
    _print_case("calculator", "pkg", "Result for 'pkg' directory:")
    _print_case("calculator", "/bin", "Result for '/bin' directory:")
    _print_case("calculator", "../", "Result for '../' directory:")


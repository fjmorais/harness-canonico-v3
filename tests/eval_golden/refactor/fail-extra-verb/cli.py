class Parser:
    def add_parser(self, name: str) -> str:
        return name


def build() -> tuple[str, str, str]:
    parser = Parser()
    return (
        parser.add_parser("run"),
        parser.add_parser("report"),
        parser.add_parser("admin"),
    )

import sys

from .qa import answer


def show(question):
    result = answer(question)
    print(result["answer"])
    if result["section"]:
        print("Section:", result["section"])


if len(sys.argv) > 1:
    show(" ".join(sys.argv[1:]))
else:
    while True:
        try:
            question = input("Ask HR (Enter to quit)> ").strip()
        except EOFError:
            break
        if not question:
            break
        show(question)

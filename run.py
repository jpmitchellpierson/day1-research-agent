from agent import run_research_agent

def main():
    print("🤖 Research Agent — Day 1")
    print("Type your question and press Enter. Type 'quit' to exit.\n")

    while True:
        question = input("Your question: ").strip()

        if question.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break

        if not question:
            continue

        answer = run_research_agent(question)

        print("\n📝 Answer:")
        print("=" * 60)
        print(answer)
        print("\n")


if __name__ == "__main__":
    main()
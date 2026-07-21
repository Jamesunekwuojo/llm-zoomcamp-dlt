import logfire
from dotenv import load_dotenv

load_dotenv()
logfire.configure()

logfire.instrument_pydantic_ai()


from ingest import load_faq_data, build_index
from agent import faq_agent, SearchDeps



def main():
    print("Loading documents and building index... (this might take a few seconds)")
    documents = load_faq_data()
    index = build_index(documents)
    deps = SearchDeps(index=index)
    
    print("Ready! You can now ask questions (type 'exit' or 'quit' to stop).")
    
    while True:
        try:
            question = input("\nYour question: ").strip()
            if question.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break
            
            if not question:
                continue
                
            print("Thinking...")
            result = faq_agent.run_sync(question, deps=deps)
            print("\nAnswer:")
            print(result.output)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()

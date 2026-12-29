import asyncio
from graph_flow import graph
from vector import create_vector_store
from cache import get_cache,set_cache,clear_cache
from agents import initialize_agent

async def main():
    create_vector_store()
    async with initialize_agent():
        while True:
            question = input(f"Ask Question: ")
            if question.lower() == 'exit':
                print(f"Agent Reply: GoodBye")
                break
            
            # Clear Cache
            if question.lower().strip() == "clear cache":
                result = clear_cache()
                if result is not None:
                    print(f"{result} cached responses cleared successfully.")
                else:
                    print("Redis is unavailable.")
                continue

            # Check Cache
            cached_response = get_cache(question)
            if cached_response is not None:
                print("Cache Hit")
                print(f"Agent Reply: {cached_response}")
                continue

            response = await graph.ainvoke({
                "question": question
            })

            # Store Response in Redis
            set_cache(question,response['result'])

            print(f"Agent Reply: {response['result']}")

if __name__ == "__main__":
    asyncio.run(main())
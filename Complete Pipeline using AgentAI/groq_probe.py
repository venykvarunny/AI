import asyncio

from app.tools.llm_factory import get_llm


async def main() -> None:
    llm = get_llm()
    print("llm_type:", type(llm).__name__)
    print("model_attr:", getattr(llm, "model", None))
    print("model_name_attr:", getattr(llm, "model_name", None))

    try:
        r = await llm.ainvoke("Say 'OK' and nothing else.")
        print("invoke_ok:", True)
        print("content_preview:", (getattr(r, "content", "") or "")[:120])
    except Exception as e:
        print("invoke_ok:", False)
        print("error:", str(e))


if __name__ == "__main__":
    asyncio.run(main())


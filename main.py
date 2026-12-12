
import utils

import os
import asyncio

async def main():
    async with utils.AsyncExitStack() as stack:
        await utils.connect_mcp(stack)
        try:
            while True:
                line = (await asyncio.to_thread(input, "You: ")).strip()
                if not line or utils.handle_command(line):
                    continue
                print(utils.model.capitalize(), ":", await utils.chat(line))
        except (KeyboardInterrupt, EOFError, asyncio.CancelledError):
            print("\nExiting...")


if __name__ == "__main__":
    utils.check_env_vars()
    asyncio.run(main())
# backend/__init__.py
import sys, asyncio

# Windows: default ProactorEventLoop doesn't support asyncio subprocess.
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
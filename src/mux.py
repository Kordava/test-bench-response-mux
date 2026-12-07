"""Correlate replies with live requests in a single asyncio event loop."""

import asyncio
from itertools import count


class Multiplexer:
    """Track only the futures belonging to active bench calls."""

    def __init__(self):
        """Start with an empty registry and a fresh ID sequence."""
        self.ids = count(1)
        self.pending = {}

    async def call(self, send, timeout):
        """Send a call and remove its entry after a reply, timeout, or cancellation."""
        correlation = next(self.ids)
        future = asyncio.get_running_loop().create_future()
        self.pending[correlation] = future
        try:
            send(correlation)
            return await asyncio.wait_for(future, timeout)
        finally:
            self.pending.pop(correlation)

    def deliver(self, correlation, response):
        """Resolve the matching live future and report whether it accepted the reply."""
        future = self.pending.get(correlation)
        if future is None or future.done():
            return False
        future.set_result(response)
        return True

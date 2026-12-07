"""Demonstrate reply correlation for two synthetic testing benches."""

import argparse
import asyncio
import json

from mux import Multiplexer


async def demo():
    """Deliver reversed replies, expire one call, and ignore its late reply."""
    mux = Multiplexer()
    sent = asyncio.Queue()
    a = asyncio.create_task(mux.call(sent.put_nowait, 2))
    a_id = await sent.get()
    b = asyncio.create_task(mux.call(sent.put_nowait, 2))
    b_id = await sent.get()
    mux.deliver(b_id, "bench B passed")
    mux.deliver(a_id, "bench A passed")
    replies = {"A": await a, "B": await b}
    expired = asyncio.create_task(mux.call(sent.put_nowait, 0))
    expired_id = await sent.get()
    try:
        replies["expired"] = await expired
    except TimeoutError:
        replies["expired"] = "timeout"
    c = asyncio.create_task(mux.call(sent.put_nowait, 2))
    c_id = await sent.get()
    replies["late_accepted"] = mux.deliver(expired_id, "late A")
    mux.deliver(c_id, "bench C passed")
    replies["C"] = await c
    replies["pending"] = len(mux.pending)
    return replies


def main():
    """Run the synthetic transport scenario and print all outcomes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["demo"])
    parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(demo(), timeout=6)), sort_keys=True))


if __name__ == "__main__":
    main()

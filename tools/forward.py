#!/usr/bin/env python3
"""Makes the compose test databases answer on their engines' usual ports, so that the pictures show the addresses a
reader knows (127.0.0.1:5432) and not the test ports. The docs connections use these ports. Runs until stopped.

  docs/tools/forward.py &                # every port below that is free
  docs/tools/forward.py 5432 3306 &      # only these

A port that something else listens on is left alone and reported: stop that server or take the pictures without it.
"""
import asyncio, sys

PORTS = {5432: 55432, 3306: 53306, 3307: 53307, 6379: 56379, 27017: 57017, 9000: 59000, 9042: 59042, 8000: 58000}


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data); await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()


def handler(target):
    async def handle(reader, writer):
        try:
            r, w = await asyncio.open_connection('127.0.0.1', target)
        except OSError:
            writer.close(); return
        await asyncio.gather(pipe(reader, w), pipe(r, writer))
    return handle


async def main():
    servers = []
    for port in [int(a) for a in sys.argv[1:]] or PORTS:
        try:
            servers.append(await asyncio.start_server(handler(PORTS[port]), '127.0.0.1', port))
        except OSError as e:
            print(f'{port}: {e.strerror}', file=sys.stderr)
    await asyncio.gather(*(s.serve_forever() for s in servers))

asyncio.run(main())

"""Measure the Python side only. No browser paint or network acknowledgement."""
import json
from time import perf_counter
from urllib.request import urlopen

import viser

from benchmark import OUT, rss, stats
from body_lab.model import Body
from viewer import Viewer


def main():
    start = perf_counter()
    body = Body()
    result = dict(init_s=perf_counter()-start, initialized_mib=rss())
    server = viser.ViserServer(host="127.0.0.1", port=8099, verbose=False)
    try:
        with urlopen(f"http://127.0.0.1:{server.get_port()}/", timeout=5) as response:
            result["http"] = response.status
        view = Viewer(body, server)
        times = []
        for i in range(22):
            view.dirty.clear()
            start = perf_counter()
            view.sliders["height"].value = .25 if i % 2 == 0 else .5
            if not view.dirty.wait(timeout=2):
                raise TimeoutError("No slider event")
            view.refresh()
            times.append((perf_counter()-start)*1000)
        result.update(repeats=20, slider_to_enqueue_ms=stats(times[2:]), rss_mib=rss())
        print(result)
        OUT.mkdir(exist_ok=True)
        (OUT/"viewer.json").write_text(json.dumps(result, indent=2)+"\n")
    finally:
        server.stop()


if __name__ == "__main__":
    main()

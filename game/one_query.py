import time
t0 = time.time()
import sys
sys.path.insert(0, ".")
from advisor import find_window, query_api, parse

bbox = find_window()
print("window:", bbox, f"({time.time()-t0:.1f}s)")
raw = query_api(bbox)
print(f"response ({time.time()-t0:.1f}s): {raw!r}")
print("parsed:", parse(raw))

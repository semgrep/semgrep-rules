import ctypes
import time
import numpy as np

# ruleid: y2038-int32-ctor
a = np.int32(time.time())
# ruleid: y2038-int32-ctor
b = np.array(timestamps, dtype=np.int32)
# ruleid: y2038-int32-ctor
c = df.created_at.astype("int32")
# ruleid: y2038-int32-ctor
d = ctypes.c_int32(int(time.time()))

# ok: y2038-int32-ctor
e = np.int64(time.time())
# ok: y2038-int32-ctor
f = np.int32(count)
# ok: y2038-int32-ctor
g = int(time.time())
# ok: y2038-int32-ctor
h = np.array(all_ts, dtype=np.int32)
# ok: y2038-int32-ctor
xs = (p0 + (p1 - p0) * ts).astype(np.int32)

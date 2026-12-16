import struct
import time
import calendar
from datetime import datetime

now = datetime.now()
created_at = int(time.time())

# ruleid: y2038-struct-pack
struct.pack("<i", int(time.time()))
# ruleid: y2038-struct-pack
struct.pack(">Hi", 1, created_at)
# ruleid: y2038-struct-pack
struct.pack("!l", int(now.timestamp()))
# ruleid: y2038-struct-pack
struct.pack_into("<i", buf, 0, self.expires_at)
# ruleid: y2038-struct-pack
struct.pack("i", calendar.timegm(now.utctimetuple()))

# ok: y2038-struct-pack
struct.pack("<q", int(time.time()))
# ok: y2038-struct-pack
struct.pack("<L", int(time.time()))
# ok: y2038-struct-pack
struct.pack("<i", count)
# ok: y2038-struct-pack
struct.pack("<i", status)

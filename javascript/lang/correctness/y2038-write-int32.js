const buf = Buffer.alloc(8);
const view = new DataView(new ArrayBuffer(8));

// ruleid: y2038-write-int32
buf.writeInt32BE(Math.floor(Date.now() / 1000), 0);
// ruleid: y2038-write-int32
buf.writeInt32LE(session.createdAt, 4);
// ruleid: y2038-write-int32
view.setInt32(0, timestamp, true);

// ok: y2038-write-int32
buf.writeBigInt64BE(BigInt(Math.floor(Date.now() / 1000)), 0);
// ok: y2038-write-int32
buf.writeInt32BE(length, 0);

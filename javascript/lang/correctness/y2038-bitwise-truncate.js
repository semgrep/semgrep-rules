// ruleid: y2038-bitwise-truncate
const a = (Date.now() / 1000) | 0;
// ruleid: y2038-bitwise-truncate
const b = ~~(new Date().getTime() / 1000);
// ruleid: y2038-bitwise-truncate
const c = (expiresAt / 1000) >> 0;

// ok: y2038-bitwise-truncate
const d = Math.floor(Date.now() / 1000);
// ok: y2038-bitwise-truncate
const e = (width / 2) | 0;
// ok: y2038-bitwise-truncate
const f = flags | 0;
// ok: y2038-bitwise-truncate
h = ((h << 5) - h + str.charCodeAt(i)) | 0;

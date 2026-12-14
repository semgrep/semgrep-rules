const tls = require('tls');
const https = require('https');
const fs = require('fs');

const key = fs.readFileSync('key.pem');
const cert = fs.readFileSync('cert.pem');

tls.createServer({
  key,
  cert,
  minVersion: 'TLSv1.3',
  // ruleid: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: 'P-384:P-521',
});

https.createServer({
  key,
  cert,
  // ruleid: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: "X25519:P-256",
}, (req, res) => res.end());

// ruleid: tls-ecdh-curve-missing-post-quantum
const ctx = tls.createSecureContext({ ecdhCurve: 'P-384' });

const CURVES = 'P-384:X25519';
tls.connect({
  host: 'example.com',
  port: 443,
  // ruleid: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: CURVES,
});

// ruleid: tls-ecdh-curve-missing-post-quantum
tls.DEFAULT_ECDH_CURVE = 'P-256:P-384';

tls.createServer({
  key,
  cert,
  // ok: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: 'X25519MLKEM768:P-384:P-521',
});

// ok: tls-ecdh-curve-missing-post-quantum
tls.createSecureContext({ ecdhCurve: 'P-384:SecP384r1MLKEM1024' });

// ok: tls-ecdh-curve-missing-post-quantum
tls.createSecureContext({ ecdhCurve: '?X25519MLKEM768:P-384' });

// ok: tls-ecdh-curve-missing-post-quantum
tls.createSecureContext({ ecdhCurve: 'auto' });

// ok: tls-ecdh-curve-missing-post-quantum
tls.createSecureContext({ ecdhCurve: 'DEFAULT' });

// ok: tls-ecdh-curve-missing-post-quantum
tls.createSecureContext({ key, cert, minVersion: 'TLSv1.3' });

// ok: tls-ecdh-curve-missing-post-quantum
tls.DEFAULT_ECDH_CURVE = 'auto';

tls.connect({
  host: 'legacy.example.com',
  port: 443,
  maxVersion: 'TLSv1.2',
  // ok: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: 'P-384',
});

tls.connect({
  host: 'example.com',
  port: 443,
  maxVersion: 'TLSv1.3',
  // ruleid: tls-ecdh-curve-missing-post-quantum
  ecdhCurve: 'P-384',
});

function fromConfig(config) {
  // ok: tls-ecdh-curve-missing-post-quantum
  return tls.createSecureContext({ ecdhCurve: config.curves });
}

module.exports = { ctx, fromConfig };

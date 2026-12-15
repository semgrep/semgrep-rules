function register(req, res) {
  // ruleid: dob-without-age-gate-js
  const dob = req.body.dateOfBirth;
  // ruleid: dob-without-age-gate-js
  const birth = req.query["dob"];
  return res.json({ dob, birth });
}

function registerGated(req, res) {
  const dob = req.body.dateOfBirth;
  const age = yearsSince(dob);
  // ok: dob-without-age-gate-js
  if (age < 18) {
    return res.status(403).end();
  }
  return res.json({ dob });
}

function registerVerified(req, res) {
  // ok: dob-without-age-gate-js
  const dob = req.body.birthDate;
  verifyAge(dob);
  return res.json({ dob });
}

function unrelated(req, res) {
  // ok: dob-without-age-gate-js
  const city = req.body.city;
  return res.json({ city });
}

app.post("/signup-gated", (req, res) => {
  const dob = req.body.dateOfBirth;
  const age = yearsSince(dob);
  // ok: dob-without-age-gate-js
  if (age < 18) {
    return res.status(403).end();
  }
  return res.json({ dob });
});

app.post("/signup-verified", (req, res) => {
  // ok: dob-without-age-gate-js
  const dob = req.body.birthDate;
  verifyAge(dob);
  return res.json({ dob });
});

app.post("/signup-open", (req, res) => {
  // ruleid: dob-without-age-gate-js
  const dob = req.body.dateOfBirth;
  return res.json({ dob });
});

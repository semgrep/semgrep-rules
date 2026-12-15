function track(user, order, form) {
  // ruleid: pii-to-analytics-js
  analytics.track("Signed Up", { email: user.email });
  // ruleid: pii-to-analytics-js
  mixpanel.people.set({ $phone: user.phone });
  // ruleid: pii-to-analytics-js
  gtag("event", "signup", { user_email: user.email });
  // ruleid: pii-to-analytics-js
  dataLayer.push({ event: "lead", pan_number: form.panNumber });
  // ruleid: pii-to-analytics-js
  Sentry.setUser({ email: user.email });
  // ok: pii-to-analytics-js
  analytics.track("Signed Up", { plan: user.plan });
  // ok: pii-to-analytics-js
  gtag("event", "purchase", { value: order.total });
}

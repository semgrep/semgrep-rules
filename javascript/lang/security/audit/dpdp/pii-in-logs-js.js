const logger = require("pino")();

function notify(user, order) {
  // ruleid: pii-in-logs-js
  console.log("welcome", user.email);
  // ruleid: pii-in-logs-js
  logger.info({ phone: user.mobileNo }, "otp sent");
  // ruleid: pii-in-logs-js
  console.error(`kyc failed for ${user.aadhaar}`);
  // ok: pii-in-logs-js
  console.log("order shipped", order.id);
  // ok: pii-in-logs-js
  logger.warn("retrying", { attempt: 3 });
  // ok: pii-in-logs-js
  console.log("email sent");
}

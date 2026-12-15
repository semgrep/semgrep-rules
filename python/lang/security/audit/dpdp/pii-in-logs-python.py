import logging

logger = logging.getLogger(__name__)
log = logger


def notify(user, order):
    # ruleid: pii-in-logs-python
    logger.info("welcome %s", user.email)
    # ruleid: pii-in-logs-python
    logging.warning("otp sent to %s", user.phone)
    # ruleid: pii-in-logs-python
    log.debug(f"kyc for {user.aadhaar_no}")
    # ruleid: pii-in-logs-python
    print("pan", pan_number)
    # ok: pii-in-logs-python
    logger.info("order %s shipped", order.id)
    # ok: pii-in-logs-python
    logger.info("user %s logged in", user.id)
    # ok: pii-in-logs-python
    logging.error("payment failed for order %s", order.ref)
    # ok: pii-in-logs-python
    logger.info("email sent")

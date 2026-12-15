import logging

logger = logging.getLogger(__name__)
log = logging.getLogger("audit")


class SignupService:
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def register(self, user):
        # ruleid: python-logger-pii-disclosure
        self.logger.info(f"Registering user {user.email}")
        # ok: python-logger-pii-disclosure
        self.logger.info(f"Registering user {user.id}")


def lazy_args(email, ssn):
    # ruleid: python-logger-pii-disclosure
    logger.info("Created account for %s", email)
    # ruleid: python-logger-pii-disclosure
    logger.debug("SSN lookup for %s returned no rows", ssn)


def fstrings(user_email, date_of_birth, phone_number):
    # ruleid: python-logger-pii-disclosure
    logger.warning(f"Password reset requested by {user_email}")
    # ruleid: python-logger-pii-disclosure
    log.info(f"Age check failed: dob={date_of_birth}")
    # ruleid: python-logger-pii-disclosure
    logging.error(f"SMS delivery to {phone_number} failed")


def percent_format(customer, social_security_number):
    # ruleid: python-logger-pii-disclosure
    logger.info("Customer email: %s" % customer.email_address)
    # ruleid: python-logger-pii-disclosure
    logger.info("Verifying %s for %s" % (social_security_number, customer.id))


def str_format(card_number, passport_number):
    # ruleid: python-logger-pii-disclosure
    logger.error("Charge declined for card {}".format(card_number))
    # ruleid: python-logger-pii-disclosure
    logger.info("Passport {p} scanned".format(p=passport_number))


def concatenation(userEmail, creditCardNumber):
    # ruleid: python-logger-pii-disclosure
    logger.info("Sending receipt to " + userEmail)
    # ruleid: python-logger-pii-disclosure
    logger.critical(creditCardNumber + " failed Luhn check")


def exceptions(email):
    try:
        pass
    except Exception:
        # ruleid: python-logger-pii-disclosure
        logger.exception("Could not send welcome mail to %s", email)
        # ok: python-logger-pii-disclosure
        logger.exception("Could not send welcome mail to user")


def safe(user, email, ssn, phone_number, emails_sent, email_verified):
    # ok: python-logger-pii-disclosure
    logger.info("Created account for user_id=%s", user.id)
    # ok: python-logger-pii-disclosure
    logger.info("Email domain: %s", email.split("@")[1])
    # ok: python-logger-pii-disclosure
    logger.info("SSN ending in %s", ssn[-4:])
    # ok: python-logger-pii-disclosure
    logger.info("Phone hash %s", hash_value(phone_number))
    # ok: python-logger-pii-disclosure
    logger.info("Sent %d emails", emails_sent)
    # ok: python-logger-pii-disclosure
    logger.info(f"email_verified={email_verified}")
    # ok: python-logger-pii-disclosure
    logger.info("The email field is required")
    # ok: python-logger-pii-disclosure
    print(f"Created account for {email}")


def hash_value(value):
    return value

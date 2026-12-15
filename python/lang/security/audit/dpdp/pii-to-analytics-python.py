import analytics
import mixpanel
import sentry_sdk


def track(user, order_total):
    # ruleid: pii-to-analytics-python
    analytics.track(user.id, "Signed Up", {"email": user.email})
    # ruleid: pii-to-analytics-python
    mixpanel.people.set(user.id, {"phone": user.mobile})
    # ruleid: pii-to-analytics-python
    sentry_sdk.set_user({"email": user.email, "id": user.id})
    # ok: pii-to-analytics-python
    analytics.track(user.id, "Signed Up", {"plan": user.plan})
    # ok: pii-to-analytics-python
    mixpanel.track(user.id, "Purchase", {"amount": order_total})

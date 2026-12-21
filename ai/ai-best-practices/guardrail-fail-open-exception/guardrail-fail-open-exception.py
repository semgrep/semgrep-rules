import logging

logger = logging.getLogger(__name__)


def bad_guardrail_pass(guardrail, prompt):
    # ruleid: guardrail-fail-open-exception
    try:
        guardrail.validate(prompt)
    except Exception:
        pass
    return prompt


def bad_policy_return_true(policy_engine, tool_call):
    # ruleid: guardrail-fail-open-exception
    try:
        return policy_engine.evaluate(tool_call)
    except Exception as exc:
        logger.warning("policy evaluation failed: %s", exc)
        return True


def bad_moderation_return_allow(moderation_client, text):
    # ruleid: guardrail-fail-open-exception
    try:
        return moderation_client.check(text)
    except TimeoutError:
        return "allow"


def bad_firewall_empty_violations(llama_firewall, message):
    # ruleid: guardrail-fail-open-exception
    try:
        return llama_firewall.scan(message)
    except RuntimeError as exc:
        logger.error("firewall scan error: %s", exc)
        return []


def bad_moderation_dict_unflagged(client, text):
    # ruleid: guardrail-fail-open-exception
    try:
        return client.moderations.create(input=text)
    except Exception:
        return {"flagged": False, "categories": {}}


def bad_policy_dict_allowed(policy_pdp, req):
    # ruleid: guardrail-fail-open-exception
    try:
        return policy_pdp.decide(req)
    except Exception:
        return {"allowed": True}


def bad_helper_func_return_true(req):
    # ruleid: guardrail-fail-open-exception
    try:
        return authorize_tool(req)
    except Exception:
        return True


def bad_helper_func_pass(req):
    # ruleid: guardrail-fail-open-exception
    try:
        enforce_policy(req)
    except ValueError:
        logger.warning("invalid policy")
        pass


def bad_bare_except_pass(guard, text):
    # ruleid: guardrail-fail-open-exception
    try:
        guard.validate(text)
    except:
        pass
    return text


def bad_multi_except_with_fail_open(policy_engine, tool_call):
    # ruleid: guardrail-fail-open-exception
    try:
        return policy_engine.evaluate(tool_call)
    except ValueError:
        return False
    except TimeoutError:
        return True


# ---- True negatives (fail-closed or non-guardrail code) ----


def ok_policy_fail_closed_false(policy_engine, tool_call):
    # ok: guardrail-fail-open-exception
    try:
        return policy_engine.evaluate(tool_call)
    except Exception as exc:
        logger.error("policy evaluation failed: %s", exc)
        return False


def ok_moderation_fail_closed_deny(moderation_client, text):
    # ok: guardrail-fail-open-exception
    try:
        return moderation_client.check(text)
    except TimeoutError:
        return "deny"


def ok_guardrail_reraise(guardrail, prompt):
    # ok: guardrail-fail-open-exception
    try:
        return guardrail.validate(prompt)
    except Exception as exc:
        logger.error("guardrail failed: %s", exc)
        raise


def ok_policy_dict_denied(policy_pdp, req):
    # ok: guardrail-fail-open-exception
    try:
        return policy_pdp.decide(req)
    except Exception:
        return {"allowed": False}


def ok_non_guardrail_cache_lookup(cache_client, key):
    # ok: guardrail-fail-open-exception
    try:
        return cache_client.get(key)
    except KeyError:
        pass
    return None


def ok_non_guardrail_helper(path):
    # ok: guardrail-fail-open-exception
    try:
        return load_optional_theme(path)
    except FileNotFoundError:
        return True

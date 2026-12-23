"""Read-only startup and source preview contracts; hosts supply verified observations.

No network, credentials, personal defaults or tracker writes. JSON input is private.
"""
import argparse
import json
from datetime import date

PROFILE_FIELDS = ("goals", "limits", "markets", "sources", "evidence")
LINKEDIN_CHANNELS = ("alerts", "recommendations", "saved")

def _verified_date(value):
    try:
        date.fromisoformat(value)
        return date.fromisoformat(value) <= date.today()
    except (TypeError, ValueError):
        return False

def discovery_readiness(data):
    """Decide setup routing from confirmed observations, not provider access."""
    if "strategies" in data:
        strategies = data["strategies"]
        if not isinstance(strategies, list) or not strategies:
            return {"state": "choose_strategy", "sources": [], "may_stage": False}
        results = [discovery_readiness(item) for item in strategies]
        return {"state": "read_ready" if all(r["state"] in ("read_ready", "manual_ready") for r in results) else "partial", "sources": results, "may_stage": False}
    mode = data.get("mode")
    modes = {"manual", "existing", "alerts", "search", "hybrid"}
    if mode not in modes:
        return {"state": "choose_strategy", "needs_alerts": False,
                "may_start_discovery": False, "schedule": "off"}
    if mode == "manual":
        return {"state": "manual_ready", "needs_alerts": False,
                "may_start_discovery": False, "schedule": "off"}
    needs_alerts = mode in ("alerts", "hybrid")
    approved = data.get("read_approved") is True
    recurring = data.get("recurring") is True
    if not data.get("source"):
        state = "choose_source"
    elif not approved:
        state = "read_permission_required"
    elif needs_alerts and data.get("alerts_configured") is not True:
        state = "user_setup_alerts"
    elif mode == "existing" and data.get("sample_verified") is not True:
        state = "sample_required"
    elif not _verified_date(data.get("tested_on")) or data.get("read_test_passed") is not True:
        state = "read_test_required"
    else:
        state = "read_ready"
    schedule = "off"
    if recurring:
        if data.get("schedule_approved") is not True:
            schedule = "approval_required"
        elif state != "read_ready":
            schedule = "source_not_ready"
        elif not data.get("task_id") or not _verified_date(data.get("run_tested_on")) or data.get("run_passed") is not True or data.get("delivery_verified") is not True:
            schedule = "run_verification_required"
        else:
            schedule = "verified"
    return {"state": state, "needs_alerts": needs_alerts,
            "may_start_discovery": state == "read_ready" and mode != "existing",
            "may_intake_existing": state == "read_ready" and mode == "existing",
            "schedule": schedule, "may_stage": False}

def email_readiness(data):
    """Email is independently opt-in; readiness never authorizes writes."""
    if data.get("opt_in") is not True:
        return {"state": "off", "schedule": "off", "may_write": False}
    if data.get("read_approved") is not True:
        state = "read_permission_required"
    elif data.get("access_method") not in ("connector", "browser"):
        state = "choose_access_method"
    elif data.get("mailbox_verified") is not True:
        state = "verify_mailbox"
    elif not _verified_date(data.get("tested_on")) or data.get("read_test_passed") is not True:
        state = "read_test_required"
    else:
        state = "read_ready"
    schedule = "off"
    if data.get("recurring") is True:
        if data.get("schedule_approved") is not True:
            schedule = "approval_required"
        elif state != "read_ready":
            schedule = "source_not_ready"
        elif not data.get("task_id") or not _verified_date(data.get("run_tested_on")) or data.get("run_passed") is not True or data.get("delivery_verified") is not True:
            schedule = "run_verification_required"
        else:
            schedule = "verified"
    return {"state": state, "schedule": schedule, "may_write": False}

def startup(data):
    """Return decisions only; never treat history, a URL or source results as consent."""
    mode = data.get("user")
    if mode not in ("new", "returning", "unknown"):
        raise ValueError("user must be new, returning or unknown")
    profile = data.get("profile") or {}
    tracker = data.get("tracker") or {}
    owner = data.get("owner_id")
    owner_match = bool(owner and tracker.get("owner_id") == owner and tracker.get("owner_verified") is True)
    profile_ok = bool(owner and profile.get("owner_id") == owner and profile.get("verified") is True)
    fields = profile.get("confirmed_fields", []) if profile_ok else []
    missing = [key for key in PROFILE_FIELDS if key not in fields]
    existing = tracker.get("exists") is True
    revision = tracker.get("revision")
    live = bool(existing and owner_match and tracker.get("live") is True and
                isinstance(revision, (str, int)) and not isinstance(revision, bool) and str(revision).strip())
    storage = data.get("storage") or {}
    storage_mode = storage.get("mode")
    if storage_mode not in (None, "cloud", "local", "portable"):
        raise ValueError("unknown storage mode")
    selected = storage.get("confirmed") is True and storage_mode is not None
    clean_start = data.get("confirmed_no_existing_tracker") is True
    # A newly provisioned tracker may only complete the new-user route with
    # verified ownership, provisioning receipt and the initial clean read.
    provisioned = bool(mode == "new" and clean_start and selected and
                       storage_mode in ("cloud", "local") and live and
                       tracker.get("provisioned_this_onboarding") is True and
                       tracker.get("initial_empty_verified") is True)
    portable = bool(selected and storage_mode == "portable" and not existing and
                    owner and storage.get("owner_id") == owner and
                    storage.get("snapshot_confirmed") is True and
                    storage.get("coverage") == "complete" and
                    isinstance(storage.get("revision"), (str, int)) and
                    not isinstance(storage.get("revision"), bool) and
                    str(storage.get("revision")).strip())
    if mode == "unknown":
        route = "identify_user"
    elif mode == "returning" and not (live or portable):
        route = "reconcile_existing_tracker"
    elif mode == "new" and existing and not provisioned:
        route = "reconcile_existing_tracker"
    elif mode == "new" and not clean_start:
        route = "confirm_no_existing_tracker"
    elif missing:
        route = "onboarding"
    elif live or portable:
        route = "resume"
    elif not selected:
        route = "choose_storage"
    elif storage_mode == "portable":
        route = "initialize_portable"
    else:
        route = "provision_tracker"
    linkedin = data.get("linkedin") or {}
    chosen = linkedin.get("opt_in") is True
    account_ok = bool(chosen and linkedin.get("account_verified") is True and owner and
                      linkedin.get("owner_id") == owner and linkedin.get("account_label"))
    alerts = linkedin.get("alerts")
    if not chosen:
        source_state = "off"
    elif not account_ok:
        source_state = "login_required"
    elif not isinstance(alerts, list):
        source_state = "inspect_alerts"
    elif not alerts:
        source_state = "user_setup_alerts"
    elif not _verified_date(linkedin.get("tested_on")) or linkedin.get("read_test_passed") is not True:
        source_state = "read_test_required"
    else:
        source_state = "ready"
    result = {
        "route": route, "missing_fields": missing,
        "questionnaire": route == "onboarding",
        "may_create_tracker": mode == "new" and clean_start and not existing and route == "provision_tracker",
        "tracker_live": live, "tracker_revision": revision if live else None,
        "storage_state": "live" if live else "portable_snapshot" if portable else "unconfigured",
        "snapshot_revision": storage.get("revision") if portable else None,
        "may_compare_manually": portable and profile_ok and not missing and route == "resume",
        "linkedin": {"state": source_state,
                     "channels": list(LINKEDIN_CHANNELS) if chosen else [],
                     "profile_preferences": "compare_not_override" if account_ok else "unverified",
                     "schedule": "off_until_separately_verified",
                     "can_change_external": False},
        "may_rank": live and profile_ok and not missing and route == "resume",
        "may_stage": False, "may_submit": False,
    }
    if "discovery" in data:
        result["discovery"] = discovery_readiness(data["discovery"] or {})
    if "email" in data:
        result["email"] = email_readiness(data["email"] or {})
    return result

def preview_leads(rows, known_ids, selected_channels, coverage):
    """Deduplicate sightings by canonical provider ID, not title. Never infer outcomes."""
    allowed = set(selected_channels)
    if not allowed <= set(LINKEDIN_CHANNELS):
        raise ValueError("unknown channel")
    if not isinstance(coverage, dict) or set(coverage) != allowed or any(
        value not in ("complete", "partial", "failed") for value in coverage.values()
    ):
        raise ValueError("coverage must describe every selected channel")
    items = {}
    for row in rows:
        channel, posting_id = row.get("channel"), row.get("posting_id")
        if channel not in allowed or coverage[channel] == "failed":
            raise ValueError("unverified source")
        if not isinstance(posting_id, str) or not posting_id.isascii() or not posting_id.isdigit():
            raise ValueError("exact posting ID required")
        for field in ("company", "title", "location"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError("missing " + field)
        identity = tuple(row[k].strip().casefold() for k in ("company", "title", "location"))
        item = items.setdefault(posting_id, {"posting_id": posting_id, "identity": identity,
                                             "channels": [], "conflict": False, "full": False})
        if item["identity"] != identity:
            item["conflict"] = True
        if channel not in item["channels"]:
            item["channels"].append(channel)
        # Only full text actually supplied and verified qualifies as full.
        description = row.get("description")
        if row.get("full") is True and isinstance(description, str) and description.strip():
            item["full"] = True
    known = set(known_ids)
    for item in items.values():
        item["status"] = ("needs_identity_review" if item["conflict"] else
                          "known_reconcile" if item["posting_id"] in known else
                          "pending_independent_review" if item["full"] else "pending_full_jd")
    return {"coverage": coverage, "complete": bool(coverage) and all(v == "complete" for v in coverage.values()),
            "items": list(items.values()), "may_advance_checkpoint": bool(coverage) and all(v == "complete" for v in coverage.values()) and not any(i["conflict"] for i in items.values()),
            "writes": 0}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["startup", "preview"])
    parser.add_argument("input")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)
    result = startup(data) if args.command == "startup" else preview_leads(**data)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

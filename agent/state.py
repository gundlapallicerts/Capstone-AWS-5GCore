GRACE_SECONDS = 60   # how long a failure must last before it becomes an incident


class IncidentTracker:
    """Turns a stream of OK/FAILING check results into incident events."""

    def __init__(self, grace=GRACE_SECONDS):
        self.grace = grace
        self.state = "OK"
        self.first_fail = None   # when we first saw FAILING
        self.detected = None     # when the incident was raised

    def update(self, status, now):
        """Feed one check result; return an event dict when the state changes, else None."""
        if status == "UNKNOWN":
            return None   # no evidence either way, so keep the current state

        if status == "FAILING":
            if self.state == "OK":
                self.state = "SUSPECT"
                self.first_fail = now
                return {"event": "suspect"}
            if self.state == "SUSPECT" and now - self.first_fail >= self.grace:
                self.state = "INCIDENT"
                self.detected = now
                return {"event": "incident", "mttd": round(now - self.first_fail)}
            return None

        # status == "OK"
        if self.state == "SUSPECT":
            self.state = "OK"
            return {"event": "cleared"}   # short blip, never became an incident
        if self.state == "INCIDENT":
            self.state = "OK"
            return {"event": "resolved", "mttr": round(now - self.first_fail)}
        return None
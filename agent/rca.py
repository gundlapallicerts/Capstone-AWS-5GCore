import json

import boto3

REGION = "us-east-1"
MODEL_ID = "us.amazon.nova-2-lite-v1:0"

SYSTEM_PROMPT = """You are a 5G core operations engineer reviewing an incident raised by a monitoring agent.
Context: the SMF must keep a PFCP (N4, UDP 8805) association with the UPF. The expected PFCP peer is the
UPF Service. Open5GS is deployed with Helm, and each upgrade or rollback is a numbered revision.
Using only the evidence given, reply with JSON only, no other text:
{"summary": "one sentence for an alert subject",
 "root_cause": "two or three sentences",
 "recommended_action": "the single next step for the operator, as a command if possible",
 "confidence": "high, medium or low"}
If the PFCP peer is not the expected Service and a Helm revision was deployed shortly before the failure,
treat that revision as the most likely cause. Recommend rolling back to the previous revision with
"helm rollback open5gs <previous revision> -n open5gs" and then
"kubectl rollout restart deployment/open5gs-smf -n open5gs", because the SMF reads its config only at startup.
Recommend actions to the operator; never claim anything was changed automatically."""

_client = boto3.client("bedrock-runtime", region_name=REGION)


def _parse(text):
    """Pull the JSON object out of the model's reply, tolerating code fences."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return {"summary": text.strip()}
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return {"summary": text.strip()}


def explain(result, evidence):
    """Ask Bedrock for a root-cause analysis of a PFCP incident."""
    payload = json.dumps({"check_result": result, "evidence": evidence}, default=str)
    try:
        resp = _client.converse(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=[{"role": "user", "content": [{"text": payload}]}],
            inferenceConfig={"maxTokens": 400, "temperature": 0.2},
        )
    except Exception as err:
        return {"error": str(err)[:200]}

    blocks = resp["output"]["message"]["content"]
    text = next((b["text"] for b in blocks if "text" in b), "")
    return _parse(text)


if __name__ == "__main__":
    # Manual test with the evidence the agent collected on 3 Dec
    sample_result = {"check": "pfcp", "status": "FAILING", "peer": "10.43.244.168", "time": "12/03 22:13:37",
                     "line": "Retry association with peer failed [10.43.244.168]:8805"}
    sample_evidence = {"peer_ip": "10.43.244.168", "peer_service": "open5gs-scp-sbi",
                       "expected_service": "open5gs-upf-pfcp", "expected_ip": "10.43.140.14",
                       "peer_is_expected": False,
                       "helm_current": {"revision": 12, "status": "deployed", "time": "2026-12-03 22:13:25 UTC"},
                       "helm_previous": {"revision": 11, "status": "superseded", "time": "2026-12-03 21:41:21 UTC"}}
    print(json.dumps(explain(sample_result, sample_evidence), indent=2))
# Scenario 1A: wrong PFCP target (gray failure)

**Fault:** `smf.config.upf.pfcp.hostname: open5gs-scp-sbi` (scenarios/scenario1a-bad-upf.yaml)
**Result:** all pods Running and SMF registered with the NRF, but PFCP to the UPF is down.

## Manual run (28 Nov 2026)
``` 
ssm-user@ip-10-0-1-153:~$ date -u
Sat Nov 28 22:11:35 UTC 2026
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ helm upgrade open5gs oci://registry-1.docker.io/gradiantcharts/open5gs --version 2.4.1 -n open5gs -f 5gSA-values.yaml -f open5gs-minimal-values.yaml -f scenario1a-bad-upf.yaml
Pulled: registry-1.docker.io/gradiantcharts/open5gs:2.4.1
Digest: sha256:b1feba2cbfa1c53bd1324c2a1b03ef52efc5a4e85401c8053972b17f1af62301
Release "open5gs" has been upgraded. Happy Helming!
NAME: open5gs
LAST DEPLOYED: Sat Nov 28 22:11:41 2026
NAMESPACE: open5gs
STATUS: deployed
REVISION: 6
TEST SUITE: None
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl rollout restart deployment/open5gs-smf -n open5gs
deployment.apps/open5gs-smf restarted
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl rollout status deployment/open5gs-smf -n open5gs
deployment "open5gs-smf" successfully rolled out
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl exec deployment/open5gs-smf -n open5gs -- grep -E '^\s*- (uri|address):' /opt/open5gs/etc/open5gs/smf.yaml
      - uri: http://open5gs-scp-sbi:7777
      - address: open5gs-scp-sbi
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl get pods -n open5gs
NAME                           READY   STATUS    RESTARTS        AGE
open5gs-nrf-7b8dbb7bc4-fxjnz   1/1     Running   2 (5h12m ago)   42h
open5gs-scp-586dbf8cc8-tlcf6   1/1     Running   2 (5h12m ago)   42h
open5gs-smf-766c5767fd-77cvj   1/1     Running   0               47s
open5gs-upf-6748bb6cdc-p27tj   1/1     Running   4 (139m ago)    42h
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ kubectl get pods -n open5gs
NAME                           READY   STATUS    RESTARTS        AGE
open5gs-nrf-7b8dbb7bc4-fxjnz   1/1     Running   2 (5h12m ago)   42h
open5gs-scp-586dbf8cc8-tlcf6   1/1     Running   2 (5h12m ago)   42h
open5gs-smf-766c5767fd-77cvj   1/1     Running   0               62s
open5gs-upf-6748bb6cdc-p27tj   1/1     Running   4 (139m ago)    42h
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl logs deployment/open5gs-smf -n open5gs | grep -i pfcp | tail -5
11/28 22:12:39.618: [smf] WARNING: Retry association with peer failed [10.43.244.168]:8805 (../src/smf/pfcp-sm.c:101)
11/28 22:12:47.122: [pfcp] WARNING: [5] LOCAL  No Reponse. Give up! for step 1 type 5 peer [10.43.244.168]:8805 (../lib/pfcp/xact.c:640)
11/28 22:12:50.622: [smf] WARNING: Retry association with peer failed [10.43.244.168]:8805 (../src/smf/pfcp-sm.c:101)
11/28 22:12:58.127: [pfcp] WARNING: [6] LOCAL  No Reponse. Give up! for step 1 type 5 peer [10.43.244.168]:8805 (../lib/pfcp/xact.c:640)
11/28 22:13:01.623: [smf] WARNING: Retry association with peer failed [10.43.244.168]:8805 (../src/smf/pfcp-sm.c:101)
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl exec deployment/open5gs-nrf -n open5gs -- curl -s --http2-prior-knowledge "http://open5gs-nrf-sbi:7777/nnrf-nfm/v1/nf-instances?nf-type=SMF"
{"_links":{"item":[{"href":"http://10.42.0.73:7777/nnrf-nfm/v1/nf-instances/b8e7d24e-eb78-41f1-b8c2-9b53a7903453"}],"self":{"href":"http://10.42.0.73:7777/nnrf-nfm/v1/nf-instances"},"totalItemCount":1}}ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ helm history open5gs -n open5gs
REVISION        UPDATED                         STATUS          CHART           APP VERSION     DESCRIPTION     
1               Fri Nov 27 04:00:57 2026        superseded      open5gs-2.4.1   2.8.0           Install complete
2               Sat Nov 28 20:18:18 2026        superseded      open5gs-2.4.1   2.8.0           Upgrade complete
3               Sat Nov 28 22:00:19 2026        superseded      open5gs-2.4.1   2.8.0           Rollback to 2   
4               Sat Nov 28 22:01:53 2026        superseded      open5gs-2.4.1   2.8.0           Upgrade complete
5               Sat Nov 28 22:05:45 2026        superseded      open5gs-2.4.1   2.8.0           Rollback to 2   
6               Sat Nov 28 22:11:41 2026        deployed        open5gs-2.4.1   2.8.0           Upgrade complete
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl get svc -n open5gs
NAME               TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)    AGE
open5gs-nrf-sbi    ClusterIP   10.43.69.177    <none>        7777/TCP   42h
open5gs-scp-sbi    ClusterIP   10.43.244.168   <none>        7777/TCP   42h
open5gs-smf-gtpc   ClusterIP   10.43.166.90    <none>        2123/UDP   42h
open5gs-smf-gtpu   ClusterIP   10.43.154.242   <none>        2152/UDP   42h
open5gs-smf-pfcp   ClusterIP   10.43.143.238   <none>        8805/UDP   42h
open5gs-smf-sbi    ClusterIP   10.43.39.186    <none>        7777/TCP   42h
open5gs-upf-gtpu   ClusterIP   10.43.150.188   <none>        2152/UDP   42h
open5gs-upf-pfcp   ClusterIP   10.43.140.14    <none>        8805/UDP   42h
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ #######Recover#######
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ date -u
Sat Nov 28 22:16:00 UTC 2026
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ helm rollback open5gs 2 -n open5gs
Rollback was a success! Happy Helming!
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$
ssm-user@ip-10-0-1-153:~$ kubectl rollout restart deployment/open5gs-smf -n open5gs
deployment.apps/open5gs-smf restarted
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ sleep 20
ssm-user@ip-10-0-1-153:~$ kubectl rollout status deployment/open5gs-smf -n open5gs
deployment "open5gs-smf" successfully rolled out
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ kubectl exec deployment/open5gs-smf -n open5gs -- grep -E '^\s*- (uri|address):' /opt/open5gs/etc/open5gs/smf.yaml
      - uri: http://open5gs-scp-sbi:7777
      - address: open5gs-upf-pfcp
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ sleep 20
ssm-user@ip-10-0-1-153:~$ kubectl logs deployment/open5gs-smf -n open5gs | grep -i pfcp | tail -3
11/28 22:16:21.023: [pfcp] INFO: pfcp_server() [10.42.0.84]:8805 (../lib/pfcp/path.c:30)
11/28 22:16:21.026: [smf] INFO: PFCP associated [10.43.140.14]:8805 (../src/smf/pfcp-sm.c:189)
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ date -u
Sat Nov 28 22:17:48 UTC 2026
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$ 
ssm-user@ip-10-0-1-153:~$

```
**Manual baseline:** outage about 4 min 40 s; recovery 21 s after rollback.

## Detected by the agent (1 Dec 2026)

```




(venv) ssm-user@ip-10-0-1-153:~/capstone$ cd ~/capstone
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ helm upgrade open5gs oci://registry-1.docker.io/gradiantcharts/open5gs --version 2.4.1 -n open5gs -f k8s/5gSA-values.yaml -f k8s/open5gs-minimal-values.yaml -f scenarios/scenario1a-bad-upf.yaml
Pulled: registry-1.docker.io/gradiantcharts/open5gs:2.4.1
Digest: sha256:b1feba2cbfa1c53bd1324c2a1b03ef52efc5a4e85401c8053972b17f1af62301
Release "open5gs" has been upgraded. Happy Helming!
NAME: open5gs
LAST DEPLOYED: Tue Dec  1 16:49:50 2026
NAMESPACE: open5gs
STATUS: deployed
REVISION: 8
TEST SUITE: None
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$
(venv) ssm-user@ip-10-0-1-153:~/capstone$ kubectl rollout restart deployment/open5gs-smf -n open5gs
deployment.apps/open5gs-smf restarted
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ kubectl rollout status deployment/open5gs-smf -n open5gs
deployment "open5gs-smf" successfully rolled out
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ sleep 30
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ python3 agent/main.py
FAILING - 10.43.244.168 - 12/01 16:51:12.556
{'check': 'pfcp', 'status': 'FAILING', 'pod': 'open5gs-smf-77df4c876-b4bf7', 'peer': '10.43.244.168', 'time': '12/01 16:51:12.556', 'line': '12/01 16:51:12.556: [smf] WARNING: Retry association with peer failed [10.43.244.168]:8805 (../src/smf/pfcp-sm.c:101)'}
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$
(venv) ssm-user@ip-10-0-1-153:~/capstone$
(venv) ssm-user@ip-10-0-1-153:~/capstone$ kubectl get pods -n open5gs
NAME                           READY   STATUS    RESTARTS        AGE
open5gs-nrf-7b8dbb7bc4-fxjnz   1/1     Running   3 (2d17h ago)   4d12h
open5gs-scp-586dbf8cc8-tlcf6   1/1     Running   3 (2d17h ago)   4d12h
open5gs-smf-77df4c876-b4bf7    1/1     Running   0               2m10s
open5gs-upf-6748bb6cdc-p27tj   1/1     Running   6 (90m ago)     4d12h
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
 ```
### After rollback

```
(venv) ssm-user@ip-10-0-1-153:~/capstone$ python3 agent/main.py
OK - 10.43.140.14 - 12/01 16:56:11.256
{'check': 'pfcp', 'status': 'OK', 'pod': 'open5gs-smf-8655d65688-2bjwq', 'peer': '10.43.140.14', 'time': '12/01 16:56:11.256', 'line': '12/01 16:56:11.256: [smf] INFO: PFCP associated [10.43.140.14]:8805 (../src/smf/pfcp-sm.c:189)'}
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 

```
## Agent incident cycle (3 Dec 2026)
```text
(venv) ssm-user@ip-10-0-1-153:~/capstone$ python3 agent/main.py
21:37:52 agent started, checking PFCP every 10s
21:37:52 OK       peer=10.43.140.14 state=OK
21:38:02 OK       peer=10.43.140.14 state=OK
21:38:12 OK       peer=10.43.140.14 state=OK
21:38:22 OK       peer=10.43.140.14 state=OK
21:38:32 OK       peer=10.43.140.14 state=OK
21:38:42 OK       peer=10.43.140.14 state=OK
21:38:52 OK       peer=10.43.140.14 state=OK
21:39:02 FAILING  peer=10.43.244.168 state=SUSPECT
21:39:02 >>> SUSPECT {'event': 'suspect'}
21:39:12 FAILING  peer=10.43.244.168 state=SUSPECT
21:39:22 FAILING  peer=10.43.244.168 state=SUSPECT
21:39:32 UNKNOWN  peer=None state=SUSPECT
21:39:42 FAILING  peer=10.43.244.168 state=SUSPECT
21:39:52 FAILING  peer=10.43.244.168 state=SUSPECT
21:40:02 FAILING  peer=10.43.244.168 state=INCIDENT
21:40:02 >>> INCIDENT {'event': 'incident', 'mttd': 60}
21:40:12 FAILING  peer=10.43.244.168 state=INCIDENT
21:40:22 FAILING  peer=10.43.244.168 state=INCIDENT
21:40:32 FAILING  peer=10.43.244.168 state=INCIDENT
21:40:42 FAILING  peer=10.43.244.168 state=INCIDENT
21:40:52 FAILING  peer=10.43.244.168 state=INCIDENT
21:41:02 FAILING  peer=10.43.244.168 state=INCIDENT
21:41:12 FAILING  peer=10.43.244.168 state=INCIDENT
21:41:22 UNKNOWN  peer=None state=INCIDENT
21:41:32 OK       peer=10.43.140.14 state=OK
21:41:32 >>> RESOLVED {'event': 'resolved', 'mttr': 150}
21:41:42 OK       peer=10.43.140.14 state=OK
21:41:52 OK       peer=10.43.140.14 state=OK
21:42:02 OK       peer=10.43.140.14 state=OK
21:42:12 OK       peer=10.43.140.14 state=OK
```
## Agent with correlation evidence (3 Dec 2026)
```
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
(venv) ssm-user@ip-10-0-1-153:~/capstone$ python3 agent/main.py
22:13:17 agent started, checking PFCP every 10s
22:13:17 OK       peer=10.43.140.14 state=OK
22:13:27 UNKNOWN  peer=None state=OK
22:13:37 FAILING  peer=10.43.244.168 state=SUSPECT
22:13:37 >>> SUSPECT {'event': 'suspect'}
22:13:47 FAILING  peer=10.43.244.168 state=SUSPECT
22:13:57 FAILING  peer=10.43.244.168 state=SUSPECT
22:14:07 FAILING  peer=10.43.244.168 state=SUSPECT
22:14:17 FAILING  peer=10.43.244.168 state=SUSPECT
22:14:27 FAILING  peer=10.43.244.168 state=SUSPECT
22:14:37 FAILING  peer=10.43.244.168 state=INCIDENT
22:14:37 >>> INCIDENT {'event': 'incident', 'mttd': 60}
22:14:37 >>> EVIDENCE {'peer_ip': '10.43.244.168', 'peer_service': 'open5gs-scp-sbi', 'expected_service': 'open5gs-upf-pfcp', 'expected_ip': '10.43.140.14', 'peer_is_expected': False, 'helm_current': {'revision': 12, 'status': 'deployed', 'time': '2026-12-03 22:13:25 UTC'}, 'helm_previous': {'revision': 11, 'status': 'superseded', 'time': '2026-12-03 21:41:21 UTC'}}
22:14:47 FAILING  peer=10.43.244.168 state=INCIDENT
22:14:57 FAILING  peer=10.43.244.168 state=INCIDENT
22:15:07 FAILING  peer=10.43.244.168 state=INCIDENT
22:15:17 FAILING  peer=10.43.244.168 state=INCIDENT
22:15:27 FAILING  peer=10.43.244.168 state=INCIDENT
22:15:37 FAILING  peer=10.43.244.168 state=INCIDENT
22:15:47 OK       peer=10.43.140.14 state=OK
22:15:47 >>> RESOLVED {'event': 'resolved', 'mttr': 130}
22:15:57 OK       peer=10.43.140.14 state=OK
^Cagent stopped
```
## End-to-end run with RCA and alerts (4 Dec 2026)
```
env) ssm-user@ip-10-0-1-153:~/capstone$ python3 agent/main.py
22:06:39 agent started, checking PFCP every 10s
22:06:39 OK       peer=10.43.140.14 state=OK
22:06:49 OK       peer=10.43.140.14 state=OK
22:06:59 UNKNOWN  peer=None state=OK
22:07:09 UNKNOWN  peer=None state=OK
22:07:19 FAILING  peer=10.43.244.168 state=SUSPECT
22:07:19 >>> SUSPECT {'event': 'suspect'}
22:07:29 FAILING  peer=10.43.244.168 state=SUSPECT
22:07:39 FAILING  peer=10.43.244.168 state=SUSPECT
22:07:49 FAILING  peer=10.43.244.168 state=SUSPECT
22:07:59 FAILING  peer=10.43.244.168 state=SUSPECT
22:08:09 FAILING  peer=10.43.244.168 state=SUSPECT
22:08:19 FAILING  peer=10.43.244.168 state=INCIDENT
22:08:19 >>> INCIDENT {'event': 'incident', 'mttd': 60}
22:08:19 >>> EVIDENCE {'peer_ip': '10.43.244.168', 'peer_service': 'open5gs-scp-sbi', 'expected_service': 'open5gs-upf-pfcp', 'expected_ip': '10.43.140.14', 'peer_is_expected': False, 'helm_current': {'revision': 14, 'status': 'deployed', 'time': '2026-12-04 22:06:51 UTC'}, 'helm_previous': {'revision': 13, 'status': 'superseded', 'time': '2026-12-03 22:15:34 UTC'}, 'rollback_command': 'helm rollback open5gs 13 -n open5gs'}
22:08:20 >>> RCA {'summary': 'SMF PFCP association failure with unexpected UPF peer', 'root_cause': 'The SMF is attempting to associate with an unexpected PFCP peer (open5gs-scp-sbi) instead of the expected UPF service (open5gs-upf-pfcp). This coincides with a recent Helm revision deployment (revision 14) at 2026-12-04 22:06:51 UTC, suggesting the new revision introduced a configuration error.', 'recommended_action': 'helm rollback open5gs 13-n open5gs && kubectl rollout restart deployment/open5gs-smf -n open5gs', 'confidence': 'high'}
22:08:20 >>> REPORTED pfcp-2026-12-04T22:07:19Z (email sent, record written)
22:08:30 FAILING  peer=10.43.244.168 state=INCIDENT
22:08:40 FAILING  peer=10.43.244.168 state=INCIDENT
22:08:50 FAILING  peer=10.43.244.168 state=INCIDENT
22:09:00 FAILING  peer=10.43.244.168 state=INCIDENT
22:09:10 FAILING  peer=10.43.244.168 state=INCIDENT
22:09:20 FAILING  peer=10.43.244.168 state=INCIDENT
22:09:30 OK       peer=10.43.140.14 state=OK
22:09:30 >>> RESOLVED {'event': 'resolved', 'mttr': 131}
22:09:30 >>> CLOSED pfcp-2026-12-04T22:07:19Z (email sent, metrics published)
22:09:40 OK       peer=10.43.140.14 state=OK
22:09:50 OK       peer=10.43.140.14 state=OK
22:10:00 OK       peer=10.43.140.14 state=OK
22:10:10 OK       peer=10.43.140.14 state=OK
22:10:20 OK       peer=10.43.140.14 state=OK
22:10:30 OK       peer=10.43.140.14 state=OK
22:10:40 OK       peer=10.43.140.14 state=OK
^Cagent stopped
(venv) ssm-user@ip-10-0-1-153:~/capstone$ 
```


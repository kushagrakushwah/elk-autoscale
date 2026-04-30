# ELK Auto-Scaling Security Stack
### IITB Trust Lab SoC 2026 — Problem 1.3

Minimal Kubernetes deployment of Kafka → Logstash → Elasticsearch → Kibana
with HPA (Horizontal Pod Autoscaler) on Logstash and Kafka.

---

## Architecture

```
[Log Producer]
     |
     v
  Kafka (HPA: 1–3 pods, CPU > 70%)
     |
     v
 Logstash (HPA: 1–5 pods, CPU > 60% | Mem > 70%)
     |
     v
Elasticsearch (StatefulSet, 1 node)
     |
     v
  Kibana (NodePort :30601)
```

---

## Prerequisites

- Kubernetes cluster (minikube / kind / cloud)
- `kubectl` configured
- metrics-server installed (required by HPA)

```bash
# Enable metrics-server on minikube
minikube addons enable metrics-server

# Or install manually
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

---

## Deploy

```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

## Verify

```bash
# All pods running
kubectl get pods -n elk-stack

# Watch HPA status
kubectl get hpa -n elk-stack -w

# Kibana UI
minikube service kibana -n elk-stack
# OR open http://<NODE_IP>:30601
```

---

## Simulate Log Load (trigger HPA)

```bash
pip install kafka-python

# Port-forward Kafka first
kubectl port-forward svc/kafka 30909:9092 -n elk-stack &

# Normal load (10 msg/s)
python scripts/simulate_logs.py

# Burst load (500 msg/s) — triggers Logstash scale-up
python scripts/simulate_logs.py --burst
```

Watch Logstash replicas increase:
```bash
kubectl get hpa logstash-hpa -n elk-stack -w
```

---

## File Structure

```
elk-autoscale/
├── k8s/
│   ├── namespace.yaml
│   ├── kafka/
│   │   ├── zookeeper.yaml
│   │   └── kafka.yaml
│   ├── elasticsearch/
│   │   └── elasticsearch.yaml
│   ├── logstash/
│   │   └── logstash.yaml        # includes ConfigMap for pipeline
│   ├── kibana/
│   │   └── kibana.yaml
│   └── hpa/
│       └── hpa.yaml             # HPA for logstash + kafka
├── logstash-config/
│   └── logstash.conf            # reference pipeline config
└── scripts/
    ├── deploy.sh
    ├── teardown.sh
    └── simulate_logs.py
```

---

## HPA Scaling Rules

| Component     | Min | Max | Scale-Up Trigger         | Scale-Down Window |
|---------------|-----|-----|--------------------------|-------------------|
| Logstash      | 1   | 5   | CPU > 60% OR Mem > 70%  | 120s              |
| Kafka         | 1   | 3   | CPU > 70%               | 180s              |

Scale-up adds 2 pods/min, scale-down removes 1 pod/min to prevent flapping.

---

## Teardown

```bash
./scripts/teardown.sh
```

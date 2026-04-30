#!/bin/bash
set -e

echo "==> [1/6] Creating namespace"
kubectl apply -f k8s/namespace.yaml

echo "==> [2/6] Deploying Zookeeper + Kafka"
kubectl apply -f k8s/kafka/zookeeper.yaml
kubectl apply -f k8s/kafka/kafka.yaml

echo "==> [3/6] Waiting for Kafka to be ready..."
kubectl rollout status deployment/kafka -n elk-stack --timeout=120s

echo "==> [4/6] Deploying Elasticsearch"
kubectl apply -f k8s/elasticsearch/elasticsearch.yaml
kubectl rollout status statefulset/elasticsearch -n elk-stack --timeout=180s

echo "==> [5/6] Deploying Logstash + Kibana"
kubectl apply -f k8s/logstash/logstash.yaml
kubectl apply -f k8s/kibana/kibana.yaml

echo "==> [6/6] Applying HPA rules"
kubectl apply -f k8s/hpa/hpa.yaml

echo ""
echo "✅ Stack deployed. Access Kibana at http://<NODE_IP>:30601"
echo "   Monitor HPA: kubectl get hpa -n elk-stack -w"

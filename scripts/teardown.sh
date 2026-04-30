#!/bin/bash
echo "==> Tearing down elk-stack namespace..."
kubectl delete namespace elk-stack --ignore-not-found
echo "✅ Done."

#!/usr/bin/env python3
"""
simulate_logs.py — Pushes fake security logs to Kafka topic 'security-logs'
to test HPA scale-up behaviour under load.

Usage:
  pip install kafka-python
  python simulate_logs.py [--burst]

Flags:
  --burst   Send 500 msgs/sec instead of 10 (triggers HPA scale-up)
"""

import argparse
import json
import random
import time
from datetime import datetime, timezone

try:
    from kafka import KafkaProducer
except ImportError:
    print("kafka-python not installed. Run: pip install kafka-python")
    raise

KAFKA_BOOTSTRAP = "localhost:30909"   # expose via NodePort or port-forward
TOPIC = "security-logs"

LEVELS   = ["INFO", "WARNING", "ERROR", "CRITICAL"]
SOURCES  = ["auth", "syslog", "cron", "kern", "sudo"]
EVENTS   = [
    "Login attempt for user root",
    "SSH connection from 192.168.1.{ip}",
    "sudo command executed by {user}",
    "Cron job triggered: /etc/cron.d/cleanup",
    "Authentication failure for user {user}",
    "Kernel: segfault at address 0x{addr}",
    "UFW BLOCK IN=eth0 SRC=10.0.0.{ip}",
]

USERS = ["root", "admin", "www-data", "deploy", "nobody"]


def make_log() -> dict:
    event = random.choice(EVENTS).format(
        ip=random.randint(1, 254),
        user=random.choice(USERS),
        addr=format(random.randint(0, 0xFFFF), 'x')
    )
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level":     random.choices(LEVELS, weights=[60, 25, 10, 5])[0],
        "source":    random.choice(SOURCES),
        "host":      f"node-{random.randint(1, 4)}",
        "message":   event,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--burst", action="store_true", help="High-volume mode")
    args = parser.parse_args()

    rate   = 500 if args.burst else 10
    delay  = 1.0 / rate

    print(f"Connecting to Kafka at {KAFKA_BOOTSTRAP}...")
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )
    print(f"Sending logs at {rate} msg/s. Press Ctrl+C to stop.\n")

    sent = 0
    try:
        while True:
            log = make_log()
            producer.send(TOPIC, log)
            sent += 1
            if sent % 100 == 0:
                print(f"  [{datetime.now().strftime('%H:%M:%S')}] Sent {sent} msgs | last: {log['level']} — {log['message']}")
            time.sleep(delay)
    except KeyboardInterrupt:
        producer.flush()
        print(f"\nDone. Total sent: {sent}")


if __name__ == "__main__":
    main()

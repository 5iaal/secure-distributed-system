import pika
import json
import time
import psycopg2
import os

SERVICE_NAME = "worker"

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "secure_db")
DB_USER = os.getenv("DB_USER", "user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = os.getenv("QUEUE_NAME", "tasks_queue")


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def log_audit(service_name, request_id, action, status, source):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO audit_logs (service_name, request_id, action, status, source)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (service_name, request_id, action, status, source)
    )
    conn.commit()
    cur.close()
    conn.close()


def log_state(request_id, state, service_name):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO request_states (request_id, state, service_name)
        VALUES (%s, %s, %s)
        """,
        (request_id, state, service_name)
    )
    conn.commit()
    cur.close()
    conn.close()


def callback(ch, method, properties, body):
    data = json.loads(body)
    request_id = data["request_id"]

    try:
        # validate internal service
        if data.get("service_secret") != "internal-secret":
            raise Exception("Unauthorized service")

        log_audit(SERVICE_NAME, request_id, "Message consumed", "success", "service")
        log_state(request_id, "CONSUMED", SERVICE_NAME)

        # simulate processing
        time.sleep(2)

        log_audit(SERVICE_NAME, request_id, "Task processed", "success", "service")
        log_state(request_id, "PROCESSED", SERVICE_NAME)

    except Exception as e:
        log_audit(SERVICE_NAME, request_id, str(e), "failure", "service")
        log_state(request_id, "FAILED", SERVICE_NAME)

    ch.basic_ack(delivery_tag=method.delivery_tag)


def start_worker():
    for _ in range(10):
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)

            print("Worker started...")
            channel.start_consuming()
        except Exception:
            time.sleep(2)


if __name__ == "__main__":
    start_worker()
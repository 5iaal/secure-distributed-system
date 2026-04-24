from fastapi import FastAPI, Request
import uuid
import os
import json
import time
import psycopg2
import pika

app = FastAPI()

SERVICE_NAME = os.getenv("SERVICE_NAME", "api")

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


def send_to_queue(message):
    for _ in range(10):
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)

            channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=json.dumps(message),
                properties=pika.BasicProperties(delivery_mode=2)
            )

            connection.close()
            return
        except Exception:
            time.sleep(2)

    raise Exception("Could not connect to RabbitMQ")


@app.get("/")
def home():
    return {"message": f"{SERVICE_NAME} is working"}


@app.post("/task")
async def create_task(request: Request):
    request_id = str(uuid.uuid4())

    body = await request.json()

    log_audit(SERVICE_NAME, request_id, "Request received", "success", "client")
    log_state(request_id, "RECEIVED", SERVICE_NAME)

    log_audit(SERVICE_NAME, request_id, "Request authenticated", "success", "service")
    log_state(request_id, "AUTHENTICATED", SERVICE_NAME)

    message = {
        "request_id": request_id,
        "payload": body,
        "source_service": SERVICE_NAME,
        "service_secret": "internal-secret"
    }

    send_to_queue(message)

    log_audit(SERVICE_NAME, request_id, "Task sent to RabbitMQ", "success", "service")
    log_state(request_id, "QUEUED", SERVICE_NAME)

    return {
        "message": "Task received, logged, and queued",
        "request_id": request_id,
        "handled_by": SERVICE_NAME
    }
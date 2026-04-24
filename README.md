# Secure Distributed System with Observability & Security Analysis

## 📌 Overview
This project implements a secure distributed system demonstrating:
- Load Balancing
- HTTPS Communication
- Asynchronous Processing (RabbitMQ)
- Rate Limiting
- Persistent Audit Logging
- Request State Tracking
- MITM Attack Analysis

---

## 🧱 System Architecture

Client  
↓  
Nginx (HTTPS + Load Balancer + Rate Limit)  
↓  
API1 | API2 | API3  
↓  
RabbitMQ  
↓  
Worker  
↓  
PostgreSQL Database  

---

## ⚙️ Technologies Used

- Python (FastAPI)
- Docker & Docker Compose
- Nginx
- RabbitMQ
- PostgreSQL
- Wireshark

---

## 🚀 How to Run

```bash
docker compose down -v
docker compose up -d --build
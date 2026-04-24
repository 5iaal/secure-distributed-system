# 🔐 Secure Distributed System with Observability & Security Analysis

## 📌 Overview
This project demonstrates a production-like secure distributed system with:

- Load Balancing using Nginx
- HTTPS Secure Communication (TLS)
- Asynchronous Processing using RabbitMQ
- Rate Limiting for protection against abuse
- Persistent Audit Logging (PostgreSQL)
- Request State Tracking
- Traffic Analysis using Wireshark
- MITM Attack Demonstration (HTTP vs HTTPS)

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
- Nginx (Load Balancer + TLS + Rate Limit)
- RabbitMQ (Message Queue)
- PostgreSQL (Database)
- Wireshark (Traffic Analysis)

---

## 🚀 How to Run

```bash
docker compose down -v
docker compose up -d --build
🔥 Features Demonstration
🔹 Load Balancing

Requests are distributed across multiple API instances.

🔹 Rate Limiting

System blocks excessive requests to prevent abuse.

🔹 HTTP Traffic (Vulnerable)

Sensitive data is visible in plaintext.

🔹 HTTPS Traffic (Secure)

All traffic is encrypted using TLS.

🔹 RabbitMQ Queue

Tasks are processed asynchronously.

🔹 System Logs

Audit logs stored in PostgreSQL.

🔹 Request State Tracking

Each request transitions through multiple states.

🔹 Docker Containers (Distributed System)

🧠 Security Insights
HTTP traffic exposes sensitive data (credentials, messages)
HTTPS encrypts all communication using TLS
Rate limiting prevents brute-force and flooding attacks
RabbitMQ decouples system components for scalability
🎯 Conclusion

This project simulates a real-world secure distributed system, combining:

Scalability (Load Balancing + Queue)
Security (HTTPS + Rate Limit)
Observability (Logging + Tracking)
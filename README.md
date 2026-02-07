# Ads Management Platform

A modern, high-performance, and containerized advertisement management platform. This suite provides a robust solution for ad delivery, performance tracking, and secure management with a cutting-edge user experience.

![Dashboard Preview](https://via.placeholder.com/1200x600?text=Ads+Management+Platform+Dashboard)

## 🚀 Overview

This system is designed to deliver advertising based on a **contractual share of impressions**. Unlike traditional platforms, it focuses on guaranteed delivery where:
- **CTR does not affect delivery priority.**
- **ML optimization does not override contractual shares.**
- **Reliability and transparency are the core pillars.**

## ✨ Features

- **Premium UI:** A stunning glassmorphic dashboard built with React 19 and Tailwind CSS v4.
- **Secure Backend:** High-performance API powered by FastAPI (Python).
- **Data Persistence:** Robust storage using PostgreSQL 15 and Redis 7 for high-speed caching.
- **Analytics:** Integrated charts and reports using Recharts.
- **Security:** Protected by **@Subodh Ad Platform Security** protocols.
- **Dockerized:** Fully containerized setup for seamless development and deployment.

## 🛠️ Tech Stack

### Frontend
- **Framework:** React 19 + Vite
- **Styling:** Tailwind CSS v4
- **Animations:** Framer Motion
- **Icons:** Lucide React
- **Data Visualization:** Recharts
- **HTTP Client:** Axios

### Backend
- **Framework:** FastAPI (Python)
- **Database:** PostgreSQL 15
- **Cache:** Redis 7
- **Database Management:** SQL via `psycopg2` / `asyncpg`

### DevOps
- **Containerization:** Docker & Docker Compose

## 📂 Project Structure

```bash
├── ad-service/         # FastAPI backend service
├── dashboard/          # React frontend dashboard
├── db/                 # Database initialization and seed scripts
├── docker-compose.yml  # Orchestration configuration
└── README.md           # Project documentation
```

## 🚦 Getting Started

### Prerequisites
- [Docker](https://www.docker.com/get-started)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/ads-management-platform.git
   cd ads-management-platform
   ```

2. **Launch the platform:**
   ```bash
   docker compose up --build
   ```

3. **Access the services:**
   - **Dashboard:** [http://localhost:5173](http://localhost:5173)
   - **Backend API:** [http://localhost:8000](http://localhost:8000)
   - **API Documentation (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

## 🔒 Security

All services are hardened using **@Subodh Ad Platform Security** architecture, ensuring integrity of impression delivery and protection of advertiser data.

---

Built with ❤️ by [Subodh]

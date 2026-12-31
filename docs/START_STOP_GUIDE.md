# PoolFolio — Start & Stop Operations Guide

This guide provides step-by-step instructions on how to **start**, **stop**, **pause**, and **resume** PoolFolio across both **Cloud Hosting** (Render, Neon, Vercel) and **Local Development** (Docker, Spring Boot, Next.js).

---

## 1. Cloud Services (Production)

### A. Render (Spring Boot Backend)

> **Note on Free Tier:** Render automatically spins down ("sleeps") the backend after 15 minutes of inactivity and automatically wakes up when someone visits your site (taking ~30–50 seconds on first request).

#### To Manually Stop / Suspend:
1. Log in to [dashboard.render.com](https://dashboard.render.com).
2. Click your service: **`poolfolio-backend`**.
3. Click the **Settings** tab (or the three dots `...` in the top right).
4. Scroll down to the bottom of the page.
5. Click **Suspend Service**.
   - *Result: The service immediately stops running, consumes 0 free tier minutes, and rejects incoming traffic.*

#### To Resume / Start:
1. Log in to [dashboard.render.com](https://dashboard.render.com).
2. Click **`poolfolio-backend`**.
3. Click the **Resume Service** button at the top banner.
   - *Result: Render boots up the container and turns `Live` within 1–2 minutes.*

---

### B. Neon (PostgreSQL Database)

> **Note on Neon:** Neon has **Auto-Suspend** built-in. If no database queries occur for 5 minutes, Neon automatically scales down compute to **0 CU** (idle/sleeping) with zero cost. It automatically wakes up within ~500ms on the next query.

#### To Manually Stop / Pause:
1. Open [console.neon.tech](https://console.neon.tech).
2. Select your project **`poolfolio-db`**.
3. Under **Branches** / **Compute**, click your compute endpoint.
4. Click **Pause**.

#### To Resume / Start:
1. Go to [console.neon.tech](https://console.neon.tech) > **`poolfolio-db`**.
2. Click **Resume** on the compute endpoint.

---

### C. Vercel (Next.js Frontend)

> **Note on Vercel:** Vercel is **serverless**. It does not run a server 24/7. It uses resources only when a user visits a page. You don't need to stop Vercel under normal circumstances.

#### To Temporarily Take Down the Site:
1. Go to [vercel.com](https://vercel.com) and click your project: **`poolfolio`**.
2. Go to **Settings** > **General**.
3. Scroll down to **Pause Project**.
4. Click **Pause**.
   - *Result: Traffic will be blocked and visitors will see a paused message.*

#### To Resume:
1. Go to [vercel.com](https://vercel.com) > **`poolfolio`** > **Settings** > **General**.
2. Click **Unpause**.

---

## 2. Local Development (On Your Computer)

### A. Local Docker (PostgreSQL & Redis)

#### To Stop Local Database Containers:
Open a PowerShell terminal in the project root (`c:\Users\gunag\projects\PoolFolio`) and run:
```powershell
docker compose down
```
*(To stop containers without deleting data, this cleanly stops PostgreSQL and Redis).*

#### To Start Local Database Containers Later:
```powershell
docker compose up -d
```
*(To verify they are running, run `docker ps`).*

---

### B. Local Spring Boot Backend

#### To Start:
Open PowerShell in `backend/`:
```powershell
cd c:\Users\gunag\projects\PoolFolio\backend
.\gradlew bootRun
```
*(The backend will be available at `http://localhost:8080`).*

#### To Stop:
Press in the terminal running the backend:
```text
Ctrl + C
```
Then type `Y` if prompted to terminate the batch job.

---

### C. Local Next.js Frontend

#### To Start:
Open PowerShell in `frontend/`:
```powershell
cd c:\Users\gunag\projects\PoolFolio\frontend
npm run dev
```
*(The frontend will be available at `http://localhost:3000`).*

#### To Stop:
Press in the terminal running the frontend:
```text
Ctrl + C
```

---

## 3. Quick Reference Cheat Sheet

| Service | Stop Action | Start Action | Standby Cost/Usage |
|---|---|---|---|
| **Render (Backend)** | Dashboard > *Suspend Service* | Dashboard > *Resume Service* | Auto-sleeps after 15m; 0 compute while sleeping |
| **Neon (Postgres)** | Dashboard > *Pause Compute* | Dashboard > *Resume Compute* | Auto-sleeps after 5m; 0 compute while sleeping |
| **Vercel (Frontend)** | Settings > *Pause Project* | Settings > *Unpause Project* | Serverless (0 standby cost) |
| **Local Docker** | `docker compose down` | `docker compose up -d` | Local PC resources only |
| **Local Spring Boot** | `Ctrl + C` in terminal | `.\gradlew bootRun` | Local PC resources only |
| **Local Next.js** | `Ctrl + C` in terminal | `npm run dev` | Local PC resources only |

# ERP Billing Demo — Frontend

React + TypeScript single-page application for the ERP Billing & Invoice
Management System.

## Stack

- **React 18** + **TypeScript** (strict mode)
- **Vite 5** — dev server & build tool
- **Tailwind CSS 3** — styling
- **TanStack Query (React Query) v5** — server state & caching
- **React Router v6** — routing & route guards
- **React Hook Form** — form state & validation
- **Recharts** — dashboard charts
- **Axios** — HTTP client

## Architecture

```
src/
├── api/          # axios client + one module per backend resource
├── components/
│   ├── ui/       # shared primitives (Button, Input, Table, Modal, ...)
│   └── layout/   # app shell (sidebar, header, AppLayout)
├── context/      # AuthContext (token + user, localStorage-backed)
├── hooks/        # useAuth
├── pages/        # one folder per feature area
│   ├── auth/
│   ├── dashboard/
│   ├── customers/
│   ├── invoices/
│   ├── users/
│   └── audit/
├── routes/       # ProtectedRoute (auth + role guard)
├── types/        # TypeScript types mirroring backend Pydantic schemas
├── utils/        # formatting, billing/GST preview calculations, cn()
├── constants.ts  # roles, invoice statuses, payment methods + labels
├── App.tsx       # route tree
└── main.tsx      # app entry point (QueryClientProvider, Router, AuthProvider)
```

See [../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) for the full design.

## Local Setup

### 1. Install dependencies

```bash
cd frontend
npm install
```

### 2. Configure environment variables (optional)

```bash
cp .env.example .env
```

By default `VITE_API_URL` is empty and the Vite dev server proxies `/api/*`
to `http://localhost:8000` (see `vite.config.ts`), so no configuration is
needed when running the backend locally on port 8000. For a production build
served separately from the API, set:

```
VITE_API_URL=https://api.example.com/api/v1
```

### 3. Run the development server

```bash
npm run dev
```

The app is served at http://localhost:5173. Sign in with the seeded admin
account (`admin@example.com` / `Admin@123`, see [../backend/README.md](../backend/README.md))
or any user created via the Users page.

### 4. Build for production

```bash
npm run build   # type-checks (tsc -b) then builds with Vite into dist/
npm run preview # preview the production build locally
```

## Pages & Features

| Area | Route(s) | Notes |
|---|---|---|
| Login | `/login` | Email/password against `/api/v1/auth/login` |
| Dashboard | `/dashboard` | KPI cards + monthly revenue bar chart |
| Customers | `/customers` | List with search, create/edit modal, delete (Admin/Finance) |
| Invoices | `/invoices`, `/invoices/new`, `/invoices/:id`, `/invoices/:id/edit` | Filterable list, line-item editor with live GST/total preview, status actions (submit/approve/reject), PDF download, payment recording & history |
| Users | `/users` | Admin-only user management |
| Audit Logs | `/audit-logs` | Admin-only activity history |

Status actions and payment recording are shown/hidden based on the signed-in
user's role and the invoice's current status, mirroring the rules enforced by
the backend (`app/services/invoice_service.py`).

## Authentication

The JWT access token and current user info are stored in `localStorage`
(`erp_token` / `erp_user`). An axios response interceptor clears storage and
dispatches an `auth:unauthorized` event on any `401`, which `AuthContext`
listens for to log the user out.

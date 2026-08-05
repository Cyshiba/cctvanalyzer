# API Gateway (NestJS)

Owns: auth (JWT/refresh/RBAC/2FA), users, roles/permissions, cases, evidence
metadata, billing (Stripe/Razorpay), admin endpoints, audit logging.
Delegates AI/media work to `ai-service` and async jobs to `worker`.

Module map (see src/modules/):
- auth/       login, refresh, 2FA (TOTP), password reset
- users/      CRUD, profile
- roles/      RBAC roles + permissions
- cases/      case management (create/assign/status)
- evidence/   evidence locker, hash verification, chain of custody
- billing/    Stripe + Razorpay, subscription plans, AI credits
- admin/      admin-only aggregation endpoints
- audit/      audit log + system log writers/readers

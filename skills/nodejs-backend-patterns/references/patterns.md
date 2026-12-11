# Node.js Backend Patterns — corrected reference

Condensed pattern reference for the nodejs-backend-patterns skill. Every phase reads this file. The code here is written for this skill: it keeps the sound ideas from the wshobson/agents original and fixes the defects found in it. Fixes are marked **FIX**.

## 1. Typed errors and the global handler

```typescript
// src/utils/errors.ts
export class AppError extends Error {
  constructor(
    public message: string,
    public statusCode = 500,
    public isOperational = true,
  ) {
    super(message);
    Object.setPrototypeOf(this, new.target.prototype);
  }
}
export class ValidationError extends AppError {
  constructor(
    message: string,
    public errors?: { field: string; message: string }[],
  ) {
    super(message, 400);
  }
}
export class NotFoundError extends AppError {
  constructor(message = "Resource not found") {
    super(message, 404);
  }
}
export class UnauthorizedError extends AppError {
  constructor(message = "Unauthorized") {
    super(message, 401);
  }
}
export class ForbiddenError extends AppError {
  constructor(message = "Forbidden") {
    super(message, 403);
  }
}
export class ConflictError extends AppError {
  constructor(message: string) {
    super(message, 409);
  }
}
```

```typescript
// src/middleware/error-handler.ts
import type { Request, Response, NextFunction } from "express";
import { AppError, ValidationError } from "../utils/errors.js";
import { logger } from "../utils/logger.js";

export function errorHandler(err: Error, req: Request, res: Response, _next: NextFunction) {
  if (err instanceof AppError) {
    return res.status(err.statusCode).json({
      status: "error",
      message: err.message,
      ...(err instanceof ValidationError && err.errors ? { errors: err.errors } : {}),
    });
  }
  logger.error({ err: err.message, stack: err.stack, url: req.url, method: req.method });
  return res.status(500).json({
    status: "error",
    message: process.env.NODE_ENV === "production" ? "Internal server error" : err.message,
  });
}

// Express only — Fastify handlers are async by design and need no wrapper.
export function asyncHandler(
  fn: (req: Request, res: Response, next: NextFunction) => Promise<unknown>,
) {
  return (req: Request, res: Response, next: NextFunction) => {
    Promise.resolve(fn(req, res, next)).catch(next);
  };
}
```

## 2. Validation middleware (Zod)

```typescript
// src/middleware/validate.ts
import type { Request, Response, NextFunction } from "express";
import type { AnyZodObject } from "zod";
import { ValidationError } from "../utils/errors.js";

export function validate(schema: AnyZodObject) {
  return async (req: Request, _res: Response, next: NextFunction) => {
    try {
      await schema.parseAsync({ body: req.body, query: req.query, params: req.params });
      next();
    } catch (err) {
      if (err instanceof Error && err.name === "ZodError") {
        // FIX: the original used Zod's deprecated `.errors`; use `.issues`.
        const issues = (err as unknown as { issues: { path: (string | number)[]; message: string }[] }).issues;
        return next(
          new ValidationError(
            "Validation failed",
            issues.map((i) => ({ field: i.path.join("."), message: i.message })),
          ),
        );
      }
      next(err);
    }
  };
}
```

## 3. Auth middleware and JWT payload

```typescript
// src/middleware/auth.ts
import type { Request, Response, NextFunction } from "express";
import jwt from "jsonwebtoken";
import { UnauthorizedError, ForbiddenError } from "../utils/errors.js";

// FIX: the original checked req.user?.roles while its payload type had no
// `roles` field, so the role check could never pass under strict TypeScript.
export interface JwtPayload {
  userId: string;
  email: string;
  roles: string[];
}

declare global {
  namespace Express {
    interface Request {
      user?: JwtPayload;
    }
  }
}

export async function authenticate(req: Request, _res: Response, next: NextFunction) {
  try {
    const token = req.headers.authorization?.replace("Bearer ", "");
    if (!token) throw new UnauthorizedError("No token provided");
    req.user = jwt.verify(token, process.env.JWT_SECRET!) as JwtPayload;
    next();
  } catch {
    next(new UnauthorizedError("Invalid token"));
  }
}

export function authorize(...roles: string[]) {
  return (req: Request, _res: Response, next: NextFunction) => {
    if (!req.user) return next(new UnauthorizedError("Not authenticated"));
    if (!roles.some((role) => req.user!.roles.includes(role))) {
      return next(new ForbiddenError("Insufficient permissions"));
    }
    next();
  };
}
```

## 4. Repository update with a column allowlist

```typescript
// src/repositories/user.repository.ts (excerpt)
import type { Pool } from "pg";

// FIX: the original built SET clauses from raw Object.keys(updates), so any
// caller-supplied key became a column name. Only allowlisted columns may
// appear in the query; anything else is rejected before SQL is built.
const ALLOWED_COLUMNS = ["name", "email"] as const;

export class UserRepository {
  constructor(private db: Pool) {}

  async update(id: string, updates: Record<string, unknown>) {
    const fields = Object.keys(updates).filter((f): f is (typeof ALLOWED_COLUMNS)[number] =>
      (ALLOWED_COLUMNS as readonly string[]).includes(f),
    );
    if (fields.length === 0) return null;
    const values = fields.map((f) => updates[f]);
    const setClause = fields.map((f, i) => `${f} = $${i + 2}`).join(", ");
    const { rows } = await this.db.query(
      `UPDATE users SET ${setClause}, updated_at = CURRENT_TIMESTAMP WHERE id = $1 RETURNING id, name, email, created_at, updated_at`,
      [id, ...values],
    );
    return rows[0] ?? null;
  }
}
```

## 5. Transaction (ShopExample order example)

```typescript
// src/services/order.service.ts (excerpt)
import type { Pool } from "pg";

export class OrderService {
  constructor(private db: Pool) {}

  async createOrder(userId: string, items: { productId: string; quantity: number; price: number }[]) {
    const client = await this.db.connect();
    try {
      await client.query("BEGIN");
      const total = items.reduce((sum, i) => sum + i.price * i.quantity, 0);
      const order = await client.query(
        "INSERT INTO orders (user_id, total, status) VALUES ($1, $2, 'placed') RETURNING id",
        [userId, total],
      );
      const orderId = order.rows[0].id as string;
      for (const item of items) {
        await client.query(
          "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES ($1, $2, $3, $4)",
          [orderId, item.productId, item.quantity, item.price],
        );
        await client.query("UPDATE products SET stock = stock - $1 WHERE id = $2", [
          item.quantity,
          item.productId,
        ]);
      }
      await client.query("COMMIT");
      return orderId;
    } catch (err) {
      await client.query("ROLLBACK");
      throw err;
    } finally {
      client.release(); // Never omit: a missing release leaks the pool.
    }
  }
}
```

## 6. Standard API response shape

```typescript
// src/utils/response.ts
import type { Response } from "express";

export const ApiResponse = {
  success<T>(res: Response, data: T, message?: string, statusCode = 200) {
    return res.status(statusCode).json({ status: "success", message, data });
  },
  error(res: Response, message: string, statusCode = 500, errors?: unknown) {
    return res.status(statusCode).json({ status: "error", message, ...(errors ? { errors } : {}) });
  },
  paginated<T>(res: Response, data: T[], page: number, limit: number, total: number) {
    return res.json({
      status: "success",
      data,
      pagination: { page, limit, total, pages: Math.ceil(total / limit) },
    });
  },
};
```

## 7. CORS and security defaults

- Express: `cors({ origin: process.env.ALLOWED_ORIGINS?.split(",") })` — explicit list only.
- Fastify: `@fastify/cors` with the same explicit list. **FIX: the original used `origin: true` (reflect any origin) — never use it in production.**
- `helmet()` on in every environment. Rate limiters: global 100/15 min per IP; auth routes 5/15 min with `skipSuccessfulRequests: true`.
- Secrets from env only. `.env.example` lists names with empty values; `.env` is gitignored.

## 8. Health check and graceful shutdown

```typescript
// src/index.ts (excerpt)
app.get("/health", async (_req, res) => {
  await pool.query("SELECT 1"); // A health check that never touches the DB cannot detect a dead DB.
  res.json({ status: "ok", uptime: process.uptime() });
});

const server = app.listen(PORT);
for (const signal of ["SIGTERM", "SIGINT"] as const) {
  process.on(signal, async () => {
    server.close();
    await pool.end();
    process.exit(0);
  });
}
```

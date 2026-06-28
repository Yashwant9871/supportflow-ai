# Contributing to SupportFlow AI

Thank you for contributing to SupportFlow AI! As an enterprise-grade platform, we maintain high standards for code quality, documentation, testing, and security.

---

## Code Style & Guidelines

### Backend (Python/FastAPI)
- **Formatting**: We follow standard PEP 8 rules.
- **Type Annotations**: All function signatures, schemas, and routes must be fully typed using Pydantic schemas and standard type hints.
- **Pydantic**: Use camelCase serialization aliases for all schema payloads to match the React frontend.
- **Database**: Write migrations inside `backend/alembic/versions/` for any schema changes. Use sync session helpers (`get_db`) with transactional safety.

### Frontend (React/TypeScript)
- **Framework**: Vite + React + TypeScript + Tailwind CSS.
- **State Management**: Utilize TanStack Query (`useQuery`, `useMutation`) for caching and database synchronizations.
- **Routing**: Define components inside `frontend/src/routes/` matching TanStack Start directory structures.
- **Typing**: Expose TypeScript interfaces in `types.ts` matching backend responses. Avoid using `any`.

---

## Pull Request Process

1. **Branch Naming**:
   - `feature/name-of-feature`
   - `bugfix/issue-description`
   - `docs/topic-name`
2. **Pre-commit Checklist**:
   - Verify backend compilation: `python -m compileall backend`
   - Verify frontend production builds: `npm run build` from `frontend` directory.
   - Run alembic upgrades if schema was edited.
   - Run seed scripts: `python -m app.seed` and verify idempotency.
3. **Submitting**:
   - Open a PR against the `main` branch.
   - Fill out the PR template checklist completely.
   - Wait for a maintainer review.

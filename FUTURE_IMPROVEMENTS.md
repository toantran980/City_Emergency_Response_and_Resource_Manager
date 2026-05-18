# Future Improvements

This document tracks non-blocking improvements identified during code review for future hardening and maintainability.

## 1) High Priority

### Insecure default admin credential path
- Location: [app.py](app.py#L65), [app.py](app.py#L92)
- Finding:
  - Password falls back to a hardcoded default.
  - Login help text displays default credentials in UI.
- Risk:
  - Accidental deployment with known credentials.
  - Trivial account compromise.
- Future improvement:
  - Remove hardcoded credential fallback.
  - Require ADMIN_PASSWORD to be set in environment for non-local modes.
  - Remove credential hints from UI and replace with generic login guidance.

## 2) Medium Priority

### Persisted incidents lose key domain fields when reloaded
- Location: [database.py](database.py#L50), [database.py](database.py#L54)
- Finding:
  - Reload path reconstructs Incident objects with placeholder start_time and duration values.
- Risk:
  - Round-trip from DB can distort scheduling and analytics outcomes.
- Future improvement:
  - Store and restore full incident fields: start_time, duration, priority, type, zone, description.
  - Add regression test for DB round-trip field integrity.

### Mongo connection handling is fragile for long-running sessions
- Location: [database.py](database.py#L12)
- Finding:
  - New MongoClient is created on each call with no shared lifecycle strategy.
- Risk:
  - Connection churn and slower failure detection when DB is unavailable.
- Future improvement:
  - Reuse a cached client/collection and configure sensible connection timeouts.
  - Add lightweight health-check handling for unavailable DB.

### Routing API can crash on invalid nodes
- Location: [algorithms/routing.py](algorithms/routing.py#L8)
- Finding:
  - dijkstra assigns distances[start] before validating that nodes exist.
- Risk:
  - KeyError if called with invalid nodes outside guarded UI paths.
- Future improvement:
  - Add defensive input validation at function entry for start and optional end.
  - Return a safe empty-path sentinel for invalid inputs.

## 3) Low Priority

### Search executes on each keystroke
- Location: [pages/4_Search.py](pages/4_Search.py#L22)
- Finding:
  - Search runs when query is non-empty even without explicit submit.
- Risk:
  - Extra rerenders and compute overhead on larger datasets.
- Future improvement:
  - Trigger search only on explicit submit button.
  - Optionally debounce input if live search is desired.

## Suggested Work Order
1. Remove insecure credential defaults and UI credential hints.
2. Fix DB round-trip data integrity for incidents.
3. Improve Mongo client lifecycle and timeout handling.
4. Add defensive validation in routing functions.
5. Refine search trigger behavior for scalability.

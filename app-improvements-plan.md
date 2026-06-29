# App.js Improvements Plan

## Overview

Apply three targeted bug fixes to `frontend/src/App.js`. Each fix is independent and self-contained. No new dependencies or structural changes are required.

---

## Sub-Task 1 — Move `appID.init()` into a `useEffect`

**Status:** [x] done

### Intent
The `appID.init()` call is currently wrapped in an IIFE that executes on every render. Because it is not inside a `useEffect`, any state update (e.g. a login attempt) triggers `init()` again. This should run exactly once, on mount.

### Expected Outcomes
- `appID.init()` is called only once, when the component first mounts.
- Error state from a failed `init()` is still captured and shown to the user.

### Todo List
1. Remove the bare IIFE block (lines 37–49 in the current file).
2. Replace it with a `React.useEffect(() => { ... }, [appID])` that contains the same async init logic inside an inner async function (since `useEffect` callbacks cannot be `async` directly).
3. Keep `setErrorState` and `setErrorMessage` calls in the `catch` block unchanged.

### Relevant Context
- File: `frontend/src/App.js`
- `appID` is created via `React.useMemo`, so it is stable across renders — using it as the `useEffect` dependency is safe and satisfies the exhaustive-deps rule.
- `errorState` and `errorMessage` state is declared just before the IIFE (lines 35–36) and must remain accessible.

---

## Sub-Task 2 — Remove `console.log(tokendata)` from `loginAction`

**Status:** [x] done

### Intent
Line 75 logs the full AppID token payload to the browser console inside the `finally` block of `loginAction`. This leaks potentially sensitive user identity data in production builds and is clearly left-over debug code.

### Expected Outcomes
- The `console.log(tokendata)` line is deleted.
- No other logic in `loginAction` is affected.

### Relevant Context
- File: `frontend/src/App.js`, inside the `loginAction` function, `finally` block.
- `tokendata` is only assigned to enable this log; once the log is removed, `tokendata` itself becomes unused (addressed in Sub-Task 3).

---

## Sub-Task 3 — Remove spurious `await` from non-Promise assignments

**Status:** [x] done

### Intent
Inside `loginAction`, three local variables are assigned using `await` on plain object property accesses (`tokens.idTokenPayload.sub`, `.name`, and the payload object itself). These are not Promises; the `await` keyword is a no-op here and misleads readers into thinking async work is happening.

### Expected Outcomes
- The three `await` keywords are removed from lines 68–70.
- The `tokendata` variable (which was only used for the removed `console.log`) is also removed.
- Behaviour is identical; the assignments to `orderid` and `name` remain correct.

### Relevant Context
- File: `frontend/src/App.js`, inside `loginAction`, inside the `try` block.
- `orderid` and `name` are passed to `orderExistCheck` in the `finally` block — they must remain in scope and correctly assigned.
- After removing `tokendata`, ensure no other reference to it exists in the function.

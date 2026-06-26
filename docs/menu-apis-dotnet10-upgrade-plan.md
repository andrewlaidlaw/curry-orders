# Plan: Upgrade menu-apis to .NET 10

## Overview

Upgrade the `menu-apis` ASP.NET Core service from **.NET 7** to **.NET 10** with full modernisation. The scope covers:

1. Bumping the target framework and all NuGet package versions.
2. Replacing Swashbuckle with Microsoft's built-in OpenAPI support + Scalar UI.
3. Removing the unused `Pomelo.EntityFrameworkCore.MySql` package (the service uses raw ADO.NET, not EF Core).
4. Updating `Program.cs` to wire up the new OpenAPI/Scalar middleware correctly.

No behaviour or data-access changes are in scope — the endpoints, controllers, models, and environment-variable configuration stay exactly as they are.

---

## Sub-Tasks

---

### Sub-Task 1 — Update the project file

**Status:** [x] done

**Intent**  
Swap the target framework and replace every NuGet package reference with a .NET 10-compatible version. This is the minimum change needed for the project to compile on .NET 10.

**Expected Outcomes**
- `<TargetFramework>` is `net10.0`.
- `Pomelo.EntityFrameworkCore.MySql` is removed entirely.
- `Microsoft.AspNetCore.OpenApi` is bumped to the .NET 10 release (`10.x`).
- `MySqlConnector` is on its latest stable release compatible with .NET 10 (`2.x` series).
- `Swashbuckle.AspNetCore` is removed.
- `Scalar.AspNetCore` is added (latest stable).

**Todo List**
1. Open `menu-apis/menu-apis.csproj`.
2. Change `<TargetFramework>net7.0</TargetFramework>` → `<TargetFramework>net10.0</TargetFramework>`.
3. Remove the `<PackageReference>` for `Pomelo.EntityFrameworkCore.MySql`.
4. Remove the `<PackageReference>` for `Swashbuckle.AspNetCore`.
5. Update `Microsoft.AspNetCore.OpenApi` version to `10.0.0`.
6. Update `MySqlConnector` to the latest compatible version (`2.4.0` or newer).
7. Add `<PackageReference Include="Scalar.AspNetCore" Version="2.*" />` (use the latest stable 2.x).

**Relevant Context**
- `menu-apis/menu-apis.csproj` — the only project file.
- Scalar NuGet: https://www.nuget.org/packages/Scalar.AspNetCore
- Microsoft.AspNetCore.OpenApi for .NET 10: ships as part of the .NET 10 SDK, package version tracks the framework.

---

### Sub-Task 2 — Update Program.cs for new OpenAPI / Scalar middleware

**Status:** [x] done

**Intent**  
Wire up the new built-in OpenAPI document generation and the Scalar UI in place of the Swashbuckle middleware. The rest of the middleware pipeline (HTTPS redirect, auth, controllers) is unchanged.

**Expected Outcomes**
- `AddSwaggerGen()` and `UseSwagger()` / `UseSwaggerUI()` calls are removed.
- `AddOpenApi()` is registered in the service collection.
- `MapOpenApi()` is called to expose the raw OpenAPI JSON endpoint.
- `MapScalarApiReference()` (from `Scalar.AspNetCore`) is called to serve the Scalar UI — **not guarded by an environment check** so it is always accessible (consistent with the existing always-on Swagger behaviour that was already in the Development block; adjust if you want dev-only).
- The app still starts, routes controllers, and redirects HTTPS as before.

**Todo List**
1. Open `menu-apis/Program.cs`.
2. Remove `builder.Services.AddEndpointsApiExplorer()`.
3. Remove `builder.Services.AddSwaggerGen()`.
4. Add `builder.Services.AddOpenApi()` (built-in .NET 10 call).
5. Remove the `if (app.Environment.IsDevelopment())` block containing `UseSwagger` / `UseSwaggerUI`.
6. After `app.UseHttpsRedirection()`, add `app.MapOpenApi()` and `app.MapScalarApiReference()`.
7. Verify `using Scalar.AspNetCore;` is referenced (implicit usings may handle this, but add explicitly if needed).

**Relevant Context**
- `menu-apis/Program.cs` — 26 lines, controller-based minimal host setup.
- Scalar integration docs: `app.MapScalarApiReference()` is the single call needed after `MapOpenApi()`.
- `Microsoft.AspNetCore.OpenApi` built-in: replaces `Swashbuckle` doc generation; no attributes need changing on controllers.

---

### Sub-Task 3 — Update launchSettings.json

**Status:** [x] done

**Intent**  
The `launchUrl` currently points to `swagger`. After switching to Scalar the correct path is `scalar/v1`. Updating this ensures `dotnet run` opens the right URL in the browser during development.

**Expected Outcomes**
- All profiles that had `"launchUrl": "swagger"` now have `"launchUrl": "scalar/v1"`.
- No other settings in the file change.

**Todo List**
1. Open `menu-apis/Properties/launchSettings.json`.
2. Find every occurrence of `"launchUrl": "swagger"`.
3. Replace with `"launchUrl": "scalar/v1"`.

**Relevant Context**
- `menu-apis/Properties/launchSettings.json` — 3 profiles (http, https, IIS Express).

---

### Sub-Task 4 — Verify the build

**Status:** [x] done

**Intent**  
Confirm the project compiles cleanly on .NET 10 with no errors or new warnings after the changes above.

**Expected Outcomes**
- `dotnet build` (targeting `net10.0`) exits with code 0 and zero errors.
- Any new warnings are reviewed and addressed if they relate to the changes made.

**Todo List**
1. Run `dotnet build menu-apis/menu-apis.csproj` from the workspace root.
2. Review build output for errors or warnings introduced by the upgrade.
3. Fix any issues found (e.g. API surface changes in `MySqlConnector` 2.4+).

**Relevant Context**
- All changed files: `menu-apis.csproj`, `Program.cs`, `launchSettings.json`.
- No test project exists, so no test run is required.

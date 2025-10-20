## Frontend Guide: Household + Dynamic Floor Plan Sync

This guide explains how the frontend should call the Household API together with the Dynamic Floor Plan API to keep the floor plan view in sync after create/update/delete operations.

### Authentication
- All endpoints require admin privileges.
- Include header: `Authorization: Bearer {access_token}`

---

## 1) Household API

Base path: `/api/v1/households`

### Create Household
- Method: `POST /api/v1/households`
- Body:
```json
{
  "code": "HL5C-01-01",
  "floor": 1,
  "unit": "01",
  "head_name": "Nguyễn Văn An",
  "phone": "0901234567",
  "cccd": null,
  "status": "active", // or "vacant"
  "note": null,
  "building_id": 1
}
```
- Response: `HouseholdPublic` (includes `household_id`, `building_id`, timestamps, etc.)

### Update Household
- Method: `PATCH /api/v1/households/{building_id}/{household_id}`
- Body (partial allowed):
```json
{
  "status": "vacant"
}
```
- Notes:
  - Status values: `active` or `vacant`.
  - You may also change `floor` and `unit` to move a household.

### Delete Household
- Method: `DELETE /api/v1/households/{building_id}/{household_id}`
- Response: `{ "message": "..." }`

---

## 2) Dynamic Floor Plan API

Base path: `/api/v1/buildings`

### Get Dynamic Floor Plan
- Method: `GET /api/v1/buildings/{building_id}/floor-plan-dynamic`
- Response shape (excerpt):
```json
{
  "building_id": 1,
  "building_name": "Khu Dân Cư Hồng Loan 5C",
  "total_floors": 5,
  "total_units_per_floor": 4,
  "floors": {
    "1": {
      "floor_number": 1,
      "floor_name": "Tầng 1",
      "units": [
        {
          "unit_id": "101",
          "unit_name": "Căn hộ 101",
          "unit_type": "apartment",
          "position": { "x": 20, "y": 20, "width": 80, "height": 60 },
          "household": {
            "household_id": 1,
            "code": "HL5C-01-01",
            "head_name": "Nguyễn Văn An",
            "status": "active",
            "phone": "0901234567"
          },
          "status": "occupied"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 220,
    "canvas_height": 180,
    "grid_size": 10
  }
}
```

Important behavior:
- Units are marked `occupied` only if there is a household with `status = active` for the corresponding `floor` and `unit`.
- If no ACTIVE household exists, the unit is `vacant` and `household` is `null`.

### Why only GET? How does it get updated?
- The dynamic floor plan is a read-only projection that is generated on-the-fly from:
  - Building structure: `total_floors`, `total_units_per_floor`, etc.
  - Household data: `floor`, `unit`, and `status` (only `active` occupies a unit).
- Therefore, the way to "update" the dynamic floor plan from the frontend is to first mutate the source of truth:
  - Create/Update/Delete a Household (e.g., change `status`, move `floor`/`unit`).
  - Or Update the Building (e.g., change `total_floors` or `total_units_per_floor`).
- Then call `GET /buildings/{building_id}/floor-plan-dynamic` again. The server recalculates the layout based on the latest data and returns the updated result.

If you need to store or edit a manual layout (drag/drop positions, custom canvas sizes), use the manual floor plan endpoint instead:
- `PATCH /api/v1/buildings/{building_id}/floor-plan` — saves a manual `floor_plan_config` (distinct from dynamic)
- `GET /api/v1/buildings/{building_id}/floor-plan` — retrieves the saved manual config

---

## 3) Frontend Call Sequence

Always pair a household mutation with a dynamic floor plan refresh for the same `building_id`.

### Create Flow
1. Call `POST /households` to create household.
2. On success, immediately call `GET /buildings/{building_id}/floor-plan-dynamic`.
3. Update UI with the returned floor plan data.

### Update Flow
1. Call `PATCH /households/{building_id}/{household_id}` (e.g., change `status`, move `floor`/`unit`, update head info).
2. On success, call `GET /buildings/{building_id}/floor-plan-dynamic`.
3. Update UI. The unit becomes:
   - `occupied` if the updated household status is `active` for that unit.
   - `vacant` if status is not `active` (e.g., `vacant`).

### Delete Flow
1. Call `DELETE /households/{building_id}/{household_id}`.
2. On success, call `GET /buildings/{building_id}/floor-plan-dynamic`.
3. Update UI; the deleted unit becomes `vacant`.

---

## 4) Practical Notes

- Caching: If you cache floor plan data, invalidate it after any household mutation (create/update/delete) for that `building_id`.
- Concurrency: If performing multiple sequential updates, debounce the floor plan refresh or chain it after the last mutation to avoid extra network load.
- Moving units: If `floor` or `unit` changes in an update, the occupancy moves to the new position after refresh.
- Errors:
  - `401/403`: Handle auth or permission issues.
  - `404`: Building or household not found.
  - `500`: Show a retry option.

---

## 5) Minimal Client Examples

### TypeScript (Fetch)
```ts
async function updateHouseholdAndRefreshPlan(token: string, buildingId: number, householdId: number, payload: any) {
  const headers = {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  };

  const res = await fetch(`/api/v1/households/${buildingId}/${householdId}`, {
    method: 'PATCH',
    headers,
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error(`Household update failed: ${res.status}`);

  const fp = await fetch(`/api/v1/buildings/${buildingId}/floor-plan-dynamic`, { headers });
  if (!fp.ok) throw new Error(`Floor plan refresh failed: ${fp.status}`);

  return fp.json();
}
```

### TypeScript (Create + Refresh)
```ts
async function createHouseholdAndRefreshPlan(token: string, payload: any) {
  const headers = {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  };

  const res = await fetch(`/api/v1/households`, {
    method: 'POST',
    headers,
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error(`Household create failed: ${res.status}`);
  const created = await res.json();

  const buildingId = created.building_id;
  const fp = await fetch(`/api/v1/buildings/${buildingId}/floor-plan-dynamic`, { headers });
  if (!fp.ok) throw new Error(`Floor plan refresh failed: ${fp.status}`);
  return fp.json();
}
```

### TypeScript (Delete + Refresh)
```ts
async function deleteHouseholdAndRefreshPlan(token: string, buildingId: number, householdId: number) {
  const headers = { 'Authorization': `Bearer ${token}` };

  const res = await fetch(`/api/v1/households/${buildingId}/${householdId}`, {
    method: 'DELETE',
    headers
  });
  if (!res.ok) throw new Error(`Household delete failed: ${res.status}`);

  const fp = await fetch(`/api/v1/buildings/${buildingId}/floor-plan-dynamic`, { headers });
  if (!fp.ok) throw new Error(`Floor plan refresh failed: ${fp.status}`);
  return fp.json();
}
```

---

## 6) QA Checklist (Frontend)
- After create/update/delete, verify the unit’s `status` and `household` field in the refreshed floor plan.
- Verify moving a household updates occupancy at the new `floor`/`unit` and vacates the old one.
- Confirm UI cache/state is invalidated between operations to avoid stale rendering.



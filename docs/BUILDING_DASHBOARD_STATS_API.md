# Building Dashboard Stats API Documentation

## Endpoint: `GET /api/v1/feedbacks/buildings/{building_id}/dashboard/stats`

### Overview
This API endpoint provides comprehensive feedback statistics for a specific building's dashboard. It returns aggregated data about feedback counts organized by status and category, enabling administrators to quickly assess the feedback situation for any building.

### Purpose
- **Building-Specific Analytics**: Get feedback statistics filtered by building ID
- **Dashboard Data**: Provide data for building management dashboards
- **Performance Monitoring**: Track feedback resolution rates per building
- **Resource Planning**: Understand feedback distribution across categories

---

## Request Details

### HTTP Method
`GET`

### URL Structure
```
GET /api/v1/feedbacks/buildings/{building_id}/dashboard/stats
```

### Path Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `building_id` | integer | Yes | The unique identifier of the building |

### Headers
| Header | Value | Required | Description |
|--------|-------|----------|-------------|
| `Authorization` | `Bearer <admin_token>` | Yes | Admin JWT token for authentication |
| `Content-Type` | `application/json` | No | Response content type |

### Authentication
- **Required**: Admin user authentication
- **Token Type**: JWT Bearer token
- **Permissions**: Admin role required

---

## Response Format

### Success Response (200 OK)

```json
{
  "building_id": 1,
  "total_feedbacks": 15,
  "by_status": {
    "Đã tiếp nhận": 5,
    "Đang xử lý": 8,
    "Đã hoàn thành": 2,
    "Đã đóng": 0
  },
  "by_category": {
    "Bảo trì - Sửa chữa": 3,
    "An ninh": 2,
    "Vệ sinh": 2,
    "Điện nước": 3,
    "Internet - WiFi": 2,
    "Thang máy": 2,
    "Bãi đỗ xe": 1,
    "Tiếng ồn": 0,
    "Khác": 0
  }
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `building_id` | integer | The building ID that was queried |
| `total_feedbacks` | integer | Total number of feedbacks for this building |
| `by_status` | object | Feedback counts grouped by status |
| `by_status.*` | integer | Number of feedbacks in each status |
| `by_category` | object | Feedback counts grouped by category |
| `by_category.*` | integer | Number of feedbacks in each category |

### Status Values (Vietnamese)
- `"Đã tiếp nhận"` - Received/Acknowledged
- `"Đang xử lý"` - In Progress
- `"Đã hoàn thành"` - Completed
- `"Đã đóng"` - Closed

### Category Values (Vietnamese)
- `"Bảo trì - Sửa chữa"` - Maintenance & Repair
- `"An ninh"` - Security
- `"Vệ sinh"` - Cleaning/Hygiene
- `"Điện nước"` - Electricity & Water
- `"Internet - WiFi"` - Internet & WiFi
- `"Thang máy"` - Elevator
- `"Bãi đỗ xe"` - Parking
- `"Tiếng ồn"` - Noise
- `"Khác"` - Other

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```
**Cause**: Missing or invalid authentication token

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```
**Cause**: User does not have admin role

### 404 Not Found
```json
{
  "detail": "Building not found"
}
```
**Cause**: Invalid building_id provided

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["path", "building_id"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt",
      "ctx": {"limit_value": 0}
    }
  ]
}
```
**Cause**: Invalid building_id format (must be positive integer)

---

## Usage Examples

### JavaScript/Fetch API
```javascript
const getBuildingDashboardStats = async (buildingId, adminToken) => {
  try {
    const response = await fetch(
      `/api/v1/feedbacks/buildings/${buildingId}/dashboard/stats`,
      {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${adminToken}`,
          'Content-Type': 'application/json'
        }
      }
    );

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const stats = await response.json();
    return stats;
  } catch (error) {
    console.error('Error fetching building dashboard stats:', error);
    throw error;
  }
};

// Usage
const stats = await getBuildingDashboardStats(3, adminToken);
console.log(`Building 3 has ${stats.total_feedbacks} total feedbacks`);
```

### Axios
```javascript
import axios from 'axios';

const getBuildingDashboardStats = async (buildingId) => {
  try {
    const response = await axios.get(
      `/api/v1/feedbacks/buildings/${buildingId}/dashboard/stats`,
      {
        headers: {
          'Authorization': `Bearer ${adminToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    
    return response.data;
  } catch (error) {
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data);
    } else if (error.request) {
      // Request made but no response
      console.error('Network Error:', error.message);
    } else {
      // Something else happened
      console.error('Error:', error.message);
    }
    throw error;
  }
};
```

### React Hook Example
```jsx
import { useState, useEffect } from 'react';

const useBuildingDashboardStats = (buildingId) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        setError(null);
        
        const response = await fetch(
          `/api/v1/feedbacks/buildings/${buildingId}/dashboard/stats`,
          {
            headers: {
              'Authorization': `Bearer ${adminToken}`,
              'Content-Type': 'application/json'
            }
          }
        );

        if (!response.ok) {
          throw new Error(`Failed to fetch stats: ${response.status}`);
        }

        const data = await response.json();
        setStats(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    if (buildingId) {
      fetchStats();
    }
  }, [buildingId]);

  return { stats, loading, error };
};

// Component usage
const BuildingDashboard = ({ buildingId }) => {
  const { stats, loading, error } = useBuildingDashboardStats(buildingId);

  if (loading) return <div>Loading dashboard stats...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!stats) return <div>No data available</div>;

  return (
    <div className="building-dashboard">
      <h2>Building {stats.building_id} Dashboard</h2>
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Feedbacks</h3>
          <p className="stat-number">{stats.total_feedbacks}</p>
        </div>
        
        <div className="stat-card">
          <h3>By Status</h3>
          <ul>
            {Object.entries(stats.by_status).map(([status, count]) => (
              <li key={status}>
                {status}: {count}
              </li>
            ))}
          </ul>
        </div>
        
        <div className="stat-card">
          <h3>By Category</h3>
          <ul>
            {Object.entries(stats.by_category).map(([category, count]) => (
              <li key={category}>
                {category}: {count}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};
```

---

## Frontend Integration Guidelines

### 1. Data Processing
```javascript
// Calculate completion rate
const calculateCompletionRate = (stats) => {
  const completed = stats.by_status['Đã hoàn thành'] || 0;
  const closed = stats.by_status['Đã đóng'] || 0;
  const total = stats.total_feedbacks;
  
  return total > 0 ? ((completed + closed) / total * 100).toFixed(1) : 0;
};

// Get top categories
const getTopCategories = (stats, limit = 3) => {
  return Object.entries(stats.by_category)
    .sort(([,a], [,b]) => b - a)
    .slice(0, limit)
    .map(([category, count]) => ({ category, count }));
};
```

### 2. Chart Data Preparation
```javascript
// Prepare data for charts
const prepareChartData = (stats) => {
  // Status chart data
  const statusChartData = {
    labels: Object.keys(stats.by_status),
    datasets: [{
      label: 'Feedbacks by Status',
      data: Object.values(stats.by_status),
      backgroundColor: [
        '#FF6384', // Red for received
        '#36A2EB', // Blue for in progress
        '#4BC0C0', // Teal for completed
        '#9966FF'  // Purple for closed
      ]
    }]
  };

  // Category chart data
  const categoryChartData = {
    labels: Object.keys(stats.by_category),
    datasets: [{
      label: 'Feedbacks by Category',
      data: Object.values(stats.by_category),
      backgroundColor: '#FF9F40'
    }]
  };

  return { statusChartData, categoryChartData };
};
```

### 3. Error Handling
```javascript
const handleApiError = (error, buildingId) => {
  if (error.response) {
    switch (error.response.status) {
      case 401:
        // Redirect to login
        window.location.href = '/login';
        break;
      case 403:
        // Show permission error
        showNotification('You do not have permission to view this data', 'error');
        break;
      case 404:
        // Show building not found error
        showNotification(`Building ${buildingId} not found`, 'error');
        break;
      default:
        showNotification('An unexpected error occurred', 'error');
    }
  } else {
    showNotification('Network error. Please check your connection.', 'error');
  }
};
```

---

## Performance Considerations

### 1. Caching
```javascript
// Implement caching to reduce API calls
const statsCache = new Map();

const getCachedStats = async (buildingId) => {
  const cacheKey = `stats_${buildingId}`;
  const cached = statsCache.get(cacheKey);
  
  if (cached && Date.now() - cached.timestamp < 300000) { // 5 minutes
    return cached.data;
  }
  
  const stats = await getBuildingDashboardStats(buildingId);
  statsCache.set(cacheKey, {
    data: stats,
    timestamp: Date.now()
  });
  
  return stats;
};
```

### 2. Loading States
```javascript
// Show appropriate loading states
const DashboardStats = ({ buildingId }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [lastUpdated, setLastUpdated] = useState(null);

  const refreshStats = async () => {
    setLoading(true);
    try {
      const data = await getBuildingDashboardStats(buildingId);
      setStats(data);
      setLastUpdated(new Date());
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="dashboard-header">
        <h2>Building {buildingId} Statistics</h2>
        <button 
          onClick={refreshStats} 
          disabled={loading}
          className="refresh-btn"
        >
          {loading ? 'Refreshing...' : 'Refresh'}
        </button>
      </div>
      
      {lastUpdated && (
        <p className="last-updated">
          Last updated: {lastUpdated.toLocaleTimeString()}
        </p>
      )}
      
      {/* Stats content */}
    </div>
  );
};
```

---

## Testing

### Sample Test Data
With the current sample data (Building ID 3), you can expect:
- **Total Feedbacks**: 15
- **Status Distribution**: Mix of "Đã tiếp nhận", "Đang xử lý", "Đã hoàn thành"
- **Category Distribution**: Various categories with realistic counts

### Test Commands
```bash
# Test with valid building ID
curl -X GET "http://127.0.0.1:8000/api/v1/feedbacks/buildings/1/dashboard/stats" \
  -H "Authorization: Bearer <admin_token>"

# Test with invalid building ID
curl -X GET "http://127.0.0.1:8000/api/v1/feedbacks/buildings/999/dashboard/stats" \
  -H "Authorization: Bearer <admin_token>"

# Test without authentication
curl -X GET "http://127.0.0.1:8000/api/v1/feedbacks/buildings/3/dashboard/stats"
```

---

## Best Practices

1. **Always handle errors gracefully** - Show user-friendly error messages
2. **Implement loading states** - Provide visual feedback during API calls
3. **Cache results** - Reduce unnecessary API calls for better performance
4. **Validate building IDs** - Ensure building_id is a positive integer
5. **Refresh data periodically** - Keep dashboard data up-to-date
6. **Use TypeScript** - Define interfaces for better type safety

This API provides all the data needed to build comprehensive building-specific feedback dashboards for your admin interface.

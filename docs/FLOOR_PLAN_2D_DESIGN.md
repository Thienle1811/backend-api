# 🗺️ 2D Floor Plan Configuration - Simplified Design

## 📋 **Overview**

A simple 2D floor plan system for apartment buildings using basic rectangles and room labels. This design focuses on practicality and ease of implementation for frontend developers.

## 🎯 **API Design Philosophy for Frontend**

### **Why This API Exists**
The Floor Plan API is designed to bridge the gap between complex building management data and intuitive visual interfaces. It serves multiple purposes:

1. **Visual Building Management**: Allow administrators to see the physical layout of buildings
2. **Unit Status Tracking**: Visualize which units are occupied, vacant, or under maintenance
3. **Interactive Navigation**: Enable users to click on units to view details or perform actions
4. **Multi-Floor Support**: Handle buildings with multiple floors efficiently
5. **Real-time Updates**: Support dynamic updates when unit statuses change

### **Frontend Integration Goals**

#### **For Administrators**
- **Building Overview**: See the entire building layout at a glance
- **Unit Management**: Click on units to view/edit unit details
- **Status Monitoring**: Quickly identify vacant units, maintenance issues
- **Floor Navigation**: Switch between floors easily
- **Bulk Operations**: Select multiple units for batch operations

#### **For Residents**
- **Location Awareness**: Understand their unit's position in the building
- **Neighbor Context**: See nearby units and their status
- **Facility Access**: Identify common areas, elevators, stairs
- **Emergency Planning**: Know evacuation routes and exits

#### **For Maintenance Staff**
- **Work Order Visualization**: See which units need attention
- **Route Planning**: Optimize maintenance routes through the building
- **Equipment Location**: Identify utility rooms, maintenance areas
- **Progress Tracking**: Update unit statuses as work is completed

### **API Response Structure Intent**

The API returns data in a specific format designed for frontend consumption:

```json
{
  "building_id": 1,
  "building_name": "Khu Dân Cư Hồng Loan 5C",
  "floor_plan_config": {
    "floors": { /* Floor data */ },
    "building_layout": { /* Canvas settings */ }
  }
}
```

**Why this structure?**
- **building_id**: Links to other building-related APIs
- **building_name**: For display headers and context
- **floor_plan_config**: Contains all visual data needed for rendering
- **floors**: Organized by floor number for easy iteration
- **building_layout**: Provides canvas dimensions and grid settings

### **Data Flow Architecture**

```
Backend Database → Floor Plan API → Frontend Component → Visual Rendering
     ↓                    ↓              ↓                    ↓
Unit Status Data → JSON Configuration → React/Vue Component → SVG/Canvas
```

**Key Design Decisions:**

1. **JSON Storage**: Floor plans stored as JSON strings in database for flexibility
2. **Client-Side Rendering**: All visual rendering happens in the frontend
3. **Stateless API**: Each request returns complete floor plan data
4. **Progressive Enhancement**: Basic rectangles can be enhanced with animations, interactions

### **Frontend Implementation Strategy**

#### **Phase 1: Basic Rendering**
- Render rectangles for each unit
- Apply status-based colors
- Add unit labels
- Implement floor switching

#### **Phase 2: Interactivity**
- Add click handlers for unit selection
- Implement hover effects
- Add unit detail modals
- Create status filtering

#### **Phase 3: Advanced Features**
- Drag-and-drop unit editing (admin only)
- Real-time updates via WebSocket
- Mobile-responsive touch interactions
- Print-friendly layouts

### **Performance Considerations**

The API is designed with frontend performance in mind:

- **Minimal Data Transfer**: Only essential positioning data is sent
- **Client-Side Caching**: Floor plans can be cached locally
- **Lazy Loading**: Load floor data only when needed
- **Responsive Images**: Canvas dimensions adapt to screen size

### **Error Handling Strategy**

The API provides graceful degradation:

```javascript
// Frontend should handle missing floor plan data
if (!floorPlanConfig || !floorPlanConfig.floors) {
  return <div>Floor plan not available</div>;
}

// Handle individual unit errors
units.forEach(unit => {
  if (!unit.position || !unit.id) {
    console.warn(`Invalid unit data: ${unit.id}`);
    return; // Skip invalid units
  }
});
```

### **Future Extensibility**

The API structure allows for future enhancements:

- **3D Visualization**: Add z-coordinates for 3D rendering
- **Animation Support**: Include transition data for smooth updates
- **Custom Themes**: Support different visual themes and color schemes
- **Accessibility**: Add ARIA labels and keyboard navigation support

## 🎯 **Core Concept**

- **Simple Rectangles**: Each room/unit is represented as a rectangle
- **Room Labels**: Text labels showing room names/numbers
- **Grid Layout**: Units arranged in a simple grid structure
- **Floor-by-Floor**: Each floor has its own layout configuration

---

## 📐 **Data Structure**

### **Simplified Floor Plan Configuration**

```json
{
  "floors": {
    "1": {
      "name": "Floor 1",
      "units": [
        {
          "id": "101",
          "name": "Unit 101",
          "type": "apartment",
          "position": {
            "x": 0,
            "y": 0,
            "width": 50,
            "height": 30
          },
          "status": "active"
        },
        {
          "id": "102", 
          "name": "Unit 102",
          "type": "apartment",
          "position": {
            "x": 60,
            "y": 0,
            "width": 50,
            "height": 30
          },
          "status": "vacant"
        }
      ]
    },
    "2": {
      "name": "Floor 2",
      "units": [
        {
          "id": "201",
          "name": "Unit 201", 
          "type": "apartment",
          "position": {
            "x": 0,
            "y": 0,
            "width": 50,
            "height": 30
          },
          "status": "active"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 200,
    "canvas_height": 300,
    "grid_size": 10
  }
}
```

---

## 🏗️ **Unit Object Structure**

### **Unit Properties**
```typescript
interface Unit {
  id: string;           // Unique identifier (e.g., "101", "102")
  name: string;         // Display name (e.g., "Unit 101", "Apartment A")
  type: string;         // Unit type: "apartment", "office", "commercial"
  position: {
    x: number;         // X coordinate (left edge)
    y: number;         // Y coordinate (top edge)  
    width: number;     // Rectangle width
    height: number;    // Rectangle height
  };
  status: string;      // "active", "vacant"
}
```

### **Position System**
- **Origin**: Top-left corner (0, 0)
- **Units**: Pixels or grid units
- **Coordinates**: X increases rightward, Y increases downward
- **Size**: Width and height in same units as coordinates

---

## 🎨 **Visual Representation**

### **Basic Rectangle Drawing**
```javascript
// Example: Draw a unit rectangle
function drawUnit(unit) {
  const rect = document.createElement('div');
  rect.style.position = 'absolute';
  rect.style.left = unit.position.x + 'px';
  rect.style.top = unit.position.y + 'px';
  rect.style.width = unit.position.width + 'px';
  rect.style.height = unit.position.height + 'px';
  rect.style.border = '2px solid #333';
  rect.style.backgroundColor = getStatusColor(unit.status);
  
  // Add unit label
  const label = document.createElement('div');
  label.textContent = unit.name;
  label.style.textAlign = 'center';
  label.style.lineHeight = unit.position.height + 'px';
  rect.appendChild(label);
  
  return rect;
}
```

### **Status Colors**
```javascript
function getStatusColor(status) {
  switch(status) {
    case 'active': return '#ffcccc';    // Light red
    case 'vacant': return '#ccffcc';    // Light green  
    default: return '#f0f0f0';         // Light gray
  }
}
```

---

## 📱 **Frontend Implementation Examples**

### **React Component Example**
```jsx
import React from 'react';

const FloorPlan = ({ floorData, canvasWidth, canvasHeight }) => {
  return (
    <div 
      className="floor-plan"
      style={{
        position: 'relative',
        width: canvasWidth,
        height: canvasHeight,
        border: '1px solid #ccc',
        backgroundColor: '#f9f9f9'
      }}
    >
      {floorData.units.map(unit => (
        <div
          key={unit.id}
          className="unit"
          style={{
            position: 'absolute',
            left: unit.position.x,
            top: unit.position.y,
            width: unit.position.width,
            height: unit.position.height,
            border: '2px solid #333',
            backgroundColor: getStatusColor(unit.status),
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '12px',
            fontWeight: 'bold'
          }}
        >
          {unit.name}
        </div>
      ))}
    </div>
  );
};

const getStatusColor = (status) => {
  const colors = {
    active: '#ffcccc',
    vacant: '#ccffcc'
  };
  return colors[status] || '#f0f0f0';
};

export default FloorPlan;
```

### **Vue.js Component Example**
```vue
<template>
  <div 
    class="floor-plan"
    :style="{
      position: 'relative',
      width: canvasWidth + 'px',
      height: canvasHeight + 'px',
      border: '1px solid #ccc',
      backgroundColor: '#f9f9f9'
    }"
  >
    <div
      v-for="unit in floorData.units"
      :key="unit.id"
      class="unit"
      :style="{
        position: 'absolute',
        left: unit.position.x + 'px',
        top: unit.position.y + 'px',
        width: unit.position.width + 'px',
        height: unit.position.height + 'px',
        border: '2px solid #333',
        backgroundColor: getStatusColor(unit.status),
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: '12px',
        fontWeight: 'bold'
      }"
    >
      {{ unit.name }}
    </div>
  </div>
</template>

<script>
export default {
  props: {
    floorData: Object,
    canvasWidth: Number,
    canvasHeight: Number
  },
  methods: {
    getStatusColor(status) {
      const colors = {
        active: '#ffcccc',
        vacant: '#ccffcc'
      };
      return colors[status] || '#f0f0f0';
    }
  }
};
</script>
```

---

## 🔧 **API Integration**

### **Understanding the Floor Plan API Endpoints**

The Floor Plan API provides two main endpoints for frontend integration:

#### **1. Get Floor Plan Data**
```javascript
// Fetch floor plan for a specific building
async function getFloorPlan(buildingId) {
  const response = await fetch(`/api/v1/buildings/${buildingId}/floor-plan`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });
  return await response.json();
}
```

**API Response Structure:**
```json
{
  "building_id": 1,
  "building_name": "Khu Dân Cư Hồng Loan 5C",
  "floor_plan_config": {
    "floors": {
      "1": {
        "name": "Floor 1",
        "units": [
          {
            "id": "101",
            "name": "Unit 101",
            "type": "apartment",
            "position": {
              "x": 0,
              "y": 0,
              "width": 50,
              "height": 30
            },
            "status": "active"
          }
        ]
      }
    },
    "building_layout": {
      "canvas_width": 200,
      "canvas_height": 300,
      "grid_size": 10
    }
  }
}
```

**Frontend Usage:**
```javascript
// Usage in React component
const FloorPlanViewer = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState(null);
  const [currentFloor, setCurrentFloor] = useState("1");

  useEffect(() => {
    const loadFloorPlan = async () => {
      try {
        const data = await getFloorPlan(buildingId);
        setFloorPlanData(data.floor_plan_config);
      } catch (error) {
        console.error('Failed to load floor plan:', error);
      }
    };
    
    loadFloorPlan();
  }, [buildingId]);

  if (!floorPlanData) {
    return <div>Loading floor plan...</div>;
  }

  const currentFloorData = floorPlanData.floors[currentFloor];
  
  return (
    <div>
      <FloorSelector 
        floors={Object.keys(floorPlanData.floors)}
        currentFloor={currentFloor}
        onFloorChange={setCurrentFloor}
      />
      <FloorPlan 
        floorData={currentFloorData}
        canvasWidth={floorPlanData.building_layout.canvas_width}
        canvasHeight={floorPlanData.building_layout.canvas_height}
      />
    </div>
  );
};
```

#### **2. Update Floor Plan**
```javascript
// Update floor plan configuration (Admin only)
async function updateFloorPlan(buildingId, floorPlanConfig) {
  const response = await fetch(`/api/v1/buildings/${buildingId}/floor-plan`, {
    method: 'PATCH',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      floor_plan_config: floorPlanConfig
    })
  });
  return await response.json();
}
```

**Frontend Implementation for Updates:**
```javascript
// Example: Update unit status
const updateUnitStatus = async (buildingId, unitId, newStatus) => {
  // Get current floor plan
  const currentData = await getFloorPlan(buildingId);
  const floorPlanConfig = currentData.floor_plan_config;
  
  // Find and update the unit
  Object.keys(floorPlanConfig.floors).forEach(floorKey => {
    const floor = floorPlanConfig.floors[floorKey];
    const unit = floor.units.find(u => u.id === unitId);
    if (unit) {
      unit.status = newStatus;
    }
  });
  
  // Send updated configuration
  await updateFloorPlan(buildingId, floorPlanConfig);
};
```

### **API Error Handling**

The API can return various error responses that frontend should handle:

```javascript
async function getFloorPlanWithErrorHandling(buildingId) {
  try {
    const response = await fetch(`/api/v1/buildings/${buildingId}/floor-plan`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });

    if (!response.ok) {
      switch (response.status) {
        case 401:
          throw new Error('Authentication required');
        case 403:
          throw new Error('Insufficient permissions');
        case 404:
          throw new Error('Building not found');
        case 500:
          throw new Error('Server error');
        default:
          throw new Error('Failed to load floor plan');
      }
    }

    const data = await response.json();
    
    // Validate response structure
    if (!data.floor_plan_config) {
      throw new Error('Invalid floor plan data');
    }
    
    return data;
  } catch (error) {
    console.error('Floor plan loading error:', error);
    throw error;
  }
}
```

### **Real-time Updates Integration**

For real-time updates, consider implementing WebSocket connections:

```javascript
// WebSocket integration for real-time updates
class FloorPlanWebSocket {
  constructor(buildingId, onUpdate) {
    this.buildingId = buildingId;
    this.onUpdate = onUpdate;
    this.ws = null;
  }

  connect() {
    this.ws = new WebSocket(`ws://localhost:8000/ws/buildings/${this.buildingId}/floor-plan`);
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'floor_plan_update') {
        this.onUpdate(data.floor_plan_config);
      }
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
    }
  }
}

// Usage in React component
const FloorPlanWithRealtime = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState(null);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    // Load initial data
    getFloorPlan(buildingId).then(setFloorPlanData);
    
    // Connect WebSocket for real-time updates
    const websocket = new FloorPlanWebSocket(buildingId, setFloorPlanData);
    websocket.connect();
    setWs(websocket);
    
    return () => {
      websocket.disconnect();
    };
  }, [buildingId]);

  // Component rendering...
};
```

### **Caching Strategy**

Implement client-side caching for better performance:

```javascript
class FloorPlanCache {
  constructor() {
    this.cache = new Map();
    this.cacheTimeout = 5 * 60 * 1000; // 5 minutes
  }

  get(buildingId) {
    const cached = this.cache.get(buildingId);
    if (cached && Date.now() - cached.timestamp < this.cacheTimeout) {
      return cached.data;
    }
    return null;
  }

  set(buildingId, data) {
    this.cache.set(buildingId, {
      data,
      timestamp: Date.now()
    });
  }

  invalidate(buildingId) {
    this.cache.delete(buildingId);
  }
}

const floorPlanCache = new FloorPlanCache();

// Enhanced getFloorPlan with caching
async function getFloorPlanCached(buildingId) {
  // Check cache first
  const cached = floorPlanCache.get(buildingId);
  if (cached) {
    return cached;
  }

  // Fetch from API
  const data = await getFloorPlan(buildingId);
  
  // Cache the result
  floorPlanCache.set(buildingId, data);
  
  return data;
}
```

---

## 🔗 **Integration with Other APIs**

The Floor Plan API is designed to work seamlessly with other building management APIs:

### **Household Management Integration**

```javascript
// Get household data and display on floor plan
const getHouseholdForUnit = async (buildingId, unitId) => {
  const response = await fetch(`/api/v1/households/${buildingId}/${unitId}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return response.json();
};

// Enhanced unit click handler
const handleUnitClick = async (unitId, buildingId) => {
  try {
    const household = await getHouseholdForUnit(buildingId, unitId);
    showUnitDetails({
      unitId,
      household: household,
      status: household.status
    });
  } catch (error) {
    // Unit might not have a household yet
    showUnitDetails({
      unitId,
      household: null,
      status: 'vacant'
    });
  }
};
```

### **User Management Integration**

```javascript
// Get users for a specific unit
const getUsersForUnit = async (buildingId, householdId) => {
  const response = await fetch(
    `/api/v1/users/buildings/${buildingId}/households/${householdId}/users`,
    { headers: { 'Authorization': `Bearer ${token}` } }
  );
  return response.json();
};

// Display user count on unit
const UnitWithUserCount = ({ unit, buildingId }) => {
  const [userCount, setUserCount] = useState(0);
  
  useEffect(() => {
    if (unit.householdId) {
      getUsersForUnit(buildingId, unit.householdId)
        .then(users => setUserCount(users.length));
    }
  }, [unit.householdId, buildingId]);

  return (
    <div className="unit" onClick={() => handleUnitClick(unit.id, buildingId)}>
      <div className="unit-name">{unit.name}</div>
      <div className="unit-users">{userCount} residents</div>
    </div>
  );
};
```

### **Feedback System Integration**

```javascript
// Get feedbacks for a unit and show visual indicators
const getFeedbacksForUnit = async (buildingId, householdId) => {
  const response = await fetch(
    `/api/v1/feedbacks/buildings/${buildingId}/households/${householdId}/feedbacks`,
    { headers: { 'Authorization': `Bearer ${token}` } }
  );
  return response.json();
};

// Visual feedback indicators
const UnitWithFeedbackIndicators = ({ unit, buildingId }) => {
  const [feedbacks, setFeedbacks] = useState([]);
  
  useEffect(() => {
    if (unit.householdId) {
      getFeedbacksForUnit(buildingId, unit.householdId)
        .then(setFeedbacks);
    }
  }, [unit.householdId, buildingId]);

  const hasOpenFeedbacks = feedbacks.some(f => f.status_id === 1 || f.status_id === 2);
  const hasUrgentFeedbacks = feedbacks.some(f => f.priority === 'urgent');

  return (
    <div 
      className={`unit ${hasOpenFeedbacks ? 'has-feedback' : ''} ${hasUrgentFeedbacks ? 'urgent' : ''}`}
      onClick={() => handleUnitClick(unit.id, buildingId)}
    >
      <div className="unit-name">{unit.name}</div>
      {hasOpenFeedbacks && <div className="feedback-indicator">⚠️</div>}
      {hasUrgentFeedbacks && <div className="urgent-indicator">🚨</div>}
    </div>
  );
};
```

### **Notice System Integration**

```javascript
// Check if unit has unread notices
const getUnreadNoticesForUnit = async (buildingId, householdId) => {
  const response = await fetch(
    `/api/v1/notices/buildings/${buildingId}/notices?household_id=${householdId}&unread_only=true`,
    { headers: { 'Authorization': `Bearer ${token}` } }
  );
  return response.json();
};

// Notice indicators on floor plan
const UnitWithNoticeIndicators = ({ unit, buildingId }) => {
  const [unreadNotices, setUnreadNotices] = useState([]);
  
  useEffect(() => {
    if (unit.householdId) {
      getUnreadNoticesForUnit(buildingId, unit.householdId)
        .then(setUnreadNotices);
    }
  }, [unit.householdId, buildingId]);

  return (
    <div 
      className={`unit ${unreadNotices.length > 0 ? 'has-notices' : ''}`}
      onClick={() => handleUnitClick(unit.id, buildingId)}
    >
      <div className="unit-name">{unit.name}</div>
      {unreadNotices.length > 0 && (
        <div className="notice-indicator">
          📢 {unreadNotices.length}
        </div>
      )}
    </div>
  );
};
```

### **Complete Integration Example**

```javascript
// Comprehensive floor plan component with all integrations
const IntegratedFloorPlan = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState(null);
  const [households, setHouseholds] = useState([]);
  const [feedbacks, setFeedbacks] = useState([]);
  const [notices, setNotices] = useState([]);

  useEffect(() => {
    const loadAllData = async () => {
      try {
        // Load floor plan
        const floorPlan = await getFloorPlan(buildingId);
        setFloorPlanData(floorPlan.floor_plan_config);

        // Load households
        const householdsData = await fetch(`/api/v1/households/?building_id=${buildingId}`, {
          headers: { 'Authorization': `Bearer ${token}` }
        }).then(r => r.json());
        setHouseholds(householdsData);

        // Load feedbacks
        const feedbacksData = await fetch(`/api/v1/feedbacks/buildings/${buildingId}/feedbacks`, {
          headers: { 'Authorization': `Bearer ${token}` }
        }).then(r => r.json());
        setFeedbacks(feedbacksData);

        // Load notices
        const noticesData = await fetch(`/api/v1/notices/buildings/${buildingId}/notices`, {
          headers: { 'Authorization': `Bearer ${token}` }
        }).then(r => r.json());
        setNotices(noticesData);

      } catch (error) {
        console.error('Failed to load building data:', error);
      }
    };

    loadAllData();
  }, [buildingId]);

  const getUnitData = (unitId) => {
    const household = households.find(h => h.code === unitId);
    const unitFeedbacks = feedbacks.filter(f => f.household_id === household?.household_id);
    const unitNotices = notices.filter(n => n.household_id === household?.household_id);
    
    return {
      household,
      feedbacks: unitFeedbacks,
      notices: unitNotices,
      hasOpenFeedbacks: unitFeedbacks.some(f => f.status_id === 1 || f.status_id === 2),
      hasUnreadNotices: unitNotices.some(n => !n.is_read)
    };
  };

  if (!floorPlanData) {
    return <div>Loading integrated floor plan...</div>;
  }

  return (
    <div className="integrated-floor-plan">
      <FloorPlan 
        floorData={floorPlanData.floors["1"]}
        canvasWidth={floorPlanData.building_layout.canvas_width}
        canvasHeight={floorPlanData.building_layout.canvas_height}
        getUnitData={getUnitData}
        onUnitClick={handleUnitClick}
      />
    </div>
  );
};
```

---

## 📊 **Sample Floor Plan Configurations**

### **Simple 4-Unit Floor**
```json
{
  "floors": {
    "1": {
      "name": "Floor 1",
      "units": [
        {
          "id": "101",
          "name": "101",
          "type": "apartment",
          "position": {"x": 10, "y": 10, "width": 40, "height": 30},
          "status": "active"
        },
        {
          "id": "102", 
          "name": "102",
          "type": "apartment",
          "position": {"x": 60, "y": 10, "width": 40, "height": 30},
          "status": "vacant"
        },
        {
          "id": "103",
          "name": "103", 
          "type": "apartment",
          "position": {"x": 10, "y": 50, "width": 40, "height": 30},
          "status": "active"
        },
        {
          "id": "104",
          "name": "104",
          "type": "apartment", 
          "position": {"x": 60, "y": 50, "width": 40, "height": 30},
          "status": "vacant"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 120,
    "canvas_height": 100,
    "grid_size": 10
  }
}
```

### **L-Shaped Floor Layout**
```json
{
  "floors": {
    "2": {
      "name": "Floor 2",
      "units": [
        {
          "id": "201",
          "name": "201",
          "type": "apartment",
          "position": {"x": 0, "y": 0, "width": 50, "height": 40},
          "status": "active"
        },
        {
          "id": "202",
          "name": "202", 
          "type": "apartment",
          "position": {"x": 60, "y": 0, "width": 50, "height": 40},
          "status": "vacant"
        },
        {
          "id": "203",
          "name": "203",
          "type": "apartment",
          "position": {"x": 0, "y": 50, "width": 30, "height": 40},
          "status": "active"
        },
        {
          "id": "204",
          "name": "204",
          "type": "apartment", 
          "position": {"x": 40, "y": 50, "width": 30, "height": 40},
          "status": "vacant"
        },
        {
          "id": "205",
          "name": "205",
          "type": "apartment",
          "position": {"x": 80, "y": 50, "width": 30, "height": 40},
          "status": "active"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 120,
    "canvas_height": 100,
    "grid_size": 10
  }
}
```

---

## 🎨 **Styling Guidelines**

### **CSS Classes**
```css
.floor-plan {
  position: relative;
  border: 1px solid #ccc;
  background-color: #f9f9f9;
  font-family: Arial, sans-serif;
}

.unit {
  position: absolute;
  border: 2px solid #333;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.2s ease;
}

.unit:hover {
  border-color: #007bff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.unit.active {
  background-color: #ffcccc;
}

.unit.vacant {
  background-color: #ccffcc;
}

.floor-label {
  position: absolute;
  top: -25px;
  left: 0;
  font-weight: bold;
  font-size: 14px;
}
```

---

## 📱 **Mobile Responsive Design**

### **Responsive Floor Plan**
```css
.floor-plan-container {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
}

.floor-plan {
  width: 100%;
  height: auto;
  aspect-ratio: 4/3; /* Maintain aspect ratio */
}

.unit {
  font-size: clamp(10px, 2vw, 14px);
}

@media (max-width: 768px) {
  .unit {
    font-size: 10px;
  }
}
```

---

## 🔄 **Interactive Features**

### **Click to View Details**
```javascript
function handleUnitClick(unit) {
  // Show unit details modal
  showUnitDetails({
    id: unit.id,
    name: unit.name,
    status: unit.status,
    type: unit.type
  });
}

// Add click listeners
document.querySelectorAll('.unit').forEach(unitElement => {
  unitElement.addEventListener('click', () => {
    const unitId = unitElement.dataset.unitId;
    const unit = findUnitById(unitId);
    handleUnitClick(unit);
  });
});
```

### **Status Filtering**
```javascript
function filterUnitsByStatus(status) {
  document.querySelectorAll('.unit').forEach(unitElement => {
    const unitStatus = unitElement.dataset.status;
    if (status === 'all' || unitStatus === status) {
      unitElement.style.display = 'flex';
    } else {
      unitElement.style.display = 'none';
    }
  });
}
```

---

## 🚀 **Implementation Checklist**

### **Frontend Developer Tasks**
- [ ] Create floor plan container component
- [ ] Implement unit rectangle rendering
- [ ] Add status-based color coding
- [ ] Implement click handlers for unit interaction
- [ ] Add responsive design for mobile
- [ ] Create floor selection interface
- [ ] Add unit filtering by status
- [ ] Implement zoom/pan functionality (optional)

### **Backend Integration**
- [ ] Fetch floor plan data from API
- [ ] Handle floor plan updates
- [ ] Implement real-time updates (optional)
- [ ] Add unit status synchronization

---

## 📚 **Related Documentation**

- [Building Management API](./BUILDING_MANAGEMENT_API.md)
- [Frontend Integration Guide](./BUILDING_FRONTEND_GUIDE.md)
- [API Endpoints](./API_ENDPOINTS.md)

---

**This simplified 2D floor plan system provides a clean, practical solution for visualizing apartment layouts! 🏢✨**

# 🗺️ 2D Floor Plan Configuration - Simplified Design

## 📋 **Overview**

A simple 2D floor plan system for apartment buildings using basic rectangles and room labels. This design focuses on practicality and ease of implementation for frontend developers.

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
          "status": "occupied"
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
          "status": "occupied"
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
  status: string;      // "occupied", "vacant", "maintenance"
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
    case 'occupied': return '#ffcccc';  // Light red
    case 'vacant': return '#ccffcc';    // Light green  
    case 'maintenance': return '#ffffcc'; // Light yellow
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
    occupied: '#ffcccc',
    vacant: '#ccffcc', 
    maintenance: '#ffffcc'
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
        occupied: '#ffcccc',
        vacant: '#ccffcc',
        maintenance: '#ffffcc'
      };
      return colors[status] || '#f0f0f0';
    }
  }
};
</script>
```

---

## 🔧 **API Integration**

### **Get Floor Plan Data**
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

// Usage
const floorPlanData = await getFloorPlan(1);
const floor1Data = floorPlanData.floor_plan_config.floors["1"];
```

### **Update Floor Plan**
```javascript
// Update floor plan configuration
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
          "status": "occupied"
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
          "status": "occupied"
        },
        {
          "id": "104",
          "name": "104",
          "type": "apartment", 
          "position": {"x": 60, "y": 50, "width": 40, "height": 30},
          "status": "maintenance"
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
          "status": "occupied"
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
          "status": "occupied"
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
          "status": "occupied"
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

.unit.occupied {
  background-color: #ffcccc;
}

.unit.vacant {
  background-color: #ccffcc;
}

.unit.maintenance {
  background-color: #ffffcc;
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

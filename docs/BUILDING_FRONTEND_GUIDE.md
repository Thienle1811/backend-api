# 🎨 Frontend Developer Guide - Building Management Features

## 📋 **Overview**

This guide provides frontend developers with everything needed to implement building management features, including the simplified 2D floor plan visualization system.

## 🚀 **Quick Start**

### **1. Authentication Setup**
```javascript
// API Base URL
const API_BASE_URL = 'https://your-api.railway.app/api/v1';

// Authentication helper
class AuthService {
  static getToken() {
    return localStorage.getItem('auth_token');
  }
  
  static setToken(token) {
    localStorage.setItem('auth_token', token);
  }
  
  static getAuthHeaders() {
    return {
      'Authorization': `Bearer ${this.getToken()}`,
      'Content-Type': 'application/json'
    };
  }
}
```

### **2. API Service Setup**
```javascript
class BuildingAPI {
  static async getBuildings(skip = 0, limit = 100, isActive = null) {
    const params = new URLSearchParams({ skip, limit });
    if (isActive !== null) params.append('is_active', isActive);
    
    const response = await fetch(`${API_BASE_URL}/buildings/?${params}`, {
      headers: AuthService.getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Failed to fetch buildings');
    return await response.json();
  }
  
  static async createBuilding(buildingData) {
    const response = await fetch(`${API_BASE_URL}/buildings/`, {
      method: 'POST',
      headers: AuthService.getAuthHeaders(),
      body: JSON.stringify(buildingData)
    });
    
    if (!response.ok) throw new Error('Failed to create building');
    return await response.json();
  }
  
  static async getFloorPlan(buildingId) {
    const response = await fetch(`${API_BASE_URL}/buildings/${buildingId}/floor-plan`, {
      headers: AuthService.getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Failed to fetch floor plan');
    return await response.json();
  }
  
  static async updateFloorPlan(buildingId, floorPlanConfig) {
    const response = await fetch(`${API_BASE_URL}/buildings/${buildingId}/floor-plan`, {
      method: 'PATCH',
      headers: AuthService.getAuthHeaders(),
      body: JSON.stringify({ floor_plan_config: floorPlanConfig })
    });
    
    if (!response.ok) throw new Error('Failed to update floor plan');
    return await response.json();
  }
}
```

---

## 🏢 **Building Management Components**

### **Building List Component**
```jsx
import React, { useState, useEffect } from 'react';

const BuildingList = () => {
  const [buildings, setBuildings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadBuildings();
  }, []);

  const loadBuildings = async () => {
    try {
      setLoading(true);
      const data = await BuildingAPI.getBuildings();
      setBuildings(data.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading buildings...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div className="building-list">
      <h2>Buildings</h2>
      <div className="buildings-grid">
        {buildings.map(building => (
          <BuildingCard 
            key={building.building_id} 
            building={building}
            onViewFloorPlan={() => handleViewFloorPlan(building.building_id)}
          />
        ))}
      </div>
    </div>
  );
};

const BuildingCard = ({ building, onViewFloorPlan }) => (
  <div className="building-card">
    <h3>{building.name}</h3>
    <p>{building.address}</p>
    <p>Floors: {building.total_floors}</p>
    <p>Units per floor: {building.total_units_per_floor}</p>
    <p>Total households: {building.total_households}</p>
    <p>Status: {building.is_active ? 'Active' : 'Inactive'}</p>
    <button onClick={onViewFloorPlan}>View Floor Plan</button>
  </div>
);
```

### **Building Creation Form**
```jsx
const BuildingForm = ({ onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    name: '',
    address: '',
    description: '',
    total_floors: 1,
    total_units_per_floor: 1,
    is_active: true
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await BuildingAPI.createBuilding(formData);
      onSubmit();
    } catch (error) {
      alert('Failed to create building: ' + error.message);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="building-form">
      <h3>Create New Building</h3>
      
      <div className="form-group">
        <label>Building Name</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({...formData, name: e.target.value})}
          required
        />
      </div>
      
      <div className="form-group">
        <label>Address</label>
        <input
          type="text"
          value={formData.address}
          onChange={(e) => setFormData({...formData, address: e.target.value})}
          required
        />
      </div>
      
      <div className="form-group">
        <label>Description</label>
        <textarea
          value={formData.description}
          onChange={(e) => setFormData({...formData, description: e.target.value})}
        />
      </div>
      
      <div className="form-row">
        <div className="form-group">
          <label>Total Floors</label>
          <input
            type="number"
            min="1"
            max="100"
            value={formData.total_floors}
            onChange={(e) => setFormData({...formData, total_floors: parseInt(e.target.value)})}
            required
          />
        </div>
        
        <div className="form-group">
          <label>Units per Floor</label>
          <input
            type="number"
            min="1"
            max="50"
            value={formData.total_units_per_floor}
            onChange={(e) => setFormData({...formData, total_units_per_floor: parseInt(e.target.value)})}
            required
          />
        </div>
      </div>
      
      <div className="form-group">
        <label>
          <input
            type="checkbox"
            checked={formData.is_active}
            onChange={(e) => setFormData({...formData, is_active: e.target.checked})}
          />
          Active
        </label>
      </div>
      
      <div className="form-actions">
        <button type="submit">Create Building</button>
        <button type="button" onClick={onCancel}>Cancel</button>
      </div>
    </form>
  );
};
```

---

## 🗺️ **Floor Plan Visualization**

### **Floor Plan Component**
```jsx
const FloorPlan = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState(null);
  const [selectedFloor, setSelectedFloor] = useState('1');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFloorPlan();
  }, [buildingId]);

  const loadFloorPlan = async () => {
    try {
      setLoading(true);
      const data = await BuildingAPI.getFloorPlan(buildingId);
      setFloorPlanData(data.floor_plan_config);
    } catch (error) {
      console.error('Failed to load floor plan:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading floor plan...</div>;
  if (!floorPlanData) return <div>No floor plan data available</div>;

  const floors = Object.keys(floorPlanData.floors || {});
  const currentFloor = floorPlanData.floors[selectedFloor];

  return (
    <div className="floor-plan-container">
      <div className="floor-plan-header">
        <h3>Floor Plan - {floorPlanData.building_name}</h3>
        <FloorSelector 
          floors={floors}
          selectedFloor={selectedFloor}
          onFloorChange={setSelectedFloor}
        />
      </div>
      
      <FloorPlanCanvas 
        floorData={currentFloor}
        canvasWidth={floorPlanData.building_layout?.canvas_width || 400}
        canvasHeight={floorPlanData.building_layout?.canvas_height || 300}
      />
    </div>
  );
};

const FloorSelector = ({ floors, selectedFloor, onFloorChange }) => (
  <div className="floor-selector">
    <label>Select Floor:</label>
    <select value={selectedFloor} onChange={(e) => onFloorChange(e.target.value)}>
      {floors.map(floor => (
        <option key={floor} value={floor}>
          {floorPlanData.floors[floor]?.name || `Floor ${floor}`}
        </option>
      ))}
    </select>
  </div>
);

const FloorPlanCanvas = ({ floorData, canvasWidth, canvasHeight }) => {
  if (!floorData || !floorData.units) {
    return <div>No units on this floor</div>;
  }

  return (
    <div 
      className="floor-plan-canvas"
      style={{
        position: 'relative',
        width: canvasWidth,
        height: canvasHeight,
        border: '2px solid #333',
        backgroundColor: '#f9f9f9',
        margin: '20px 0'
      }}
    >
      {floorData.units.map(unit => (
        <UnitRectangle 
          key={unit.id}
          unit={unit}
          onClick={() => handleUnitClick(unit)}
        />
      ))}
    </div>
  );
};

const UnitRectangle = ({ unit, onClick }) => {
  const getStatusColor = (status) => {
    const colors = {
      occupied: '#ffcccc',
      vacant: '#ccffcc',
      maintenance: '#ffffcc'
    };
    return colors[status] || '#f0f0f0';
  };

  return (
    <div
      className="unit-rectangle"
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
        fontWeight: 'bold',
        cursor: 'pointer',
        transition: 'all 0.2s ease'
      }}
      onClick={onClick}
      onMouseEnter={(e) => {
        e.target.style.borderColor = '#007bff';
        e.target.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
      }}
      onMouseLeave={(e) => {
        e.target.style.borderColor = '#333';
        e.target.style.boxShadow = 'none';
      }}
    >
      {unit.name}
    </div>
  );
};
```

---

## 🎨 **CSS Styles**

### **Building Management Styles**
```css
/* Building List */
.building-list {
  padding: 20px;
}

.buildings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.building-card {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 20px;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  transition: transform 0.2s ease;
}

.building-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.building-card h3 {
  margin: 0 0 10px 0;
  color: #333;
}

.building-card p {
  margin: 5px 0;
  color: #666;
}

.building-card button {
  background: #007bff;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 10px;
}

.building-card button:hover {
  background: #0056b3;
}

/* Building Form */
.building-form {
  max-width: 500px;
  margin: 0 auto;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: white;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-row {
  display: flex;
  gap: 15px;
}

.form-row .form-group {
  flex: 1;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
}

.form-actions button {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.form-actions button[type="submit"] {
  background: #28a745;
  color: white;
}

.form-actions button[type="button"] {
  background: #6c757d;
  color: white;
}

/* Floor Plan */
.floor-plan-container {
  padding: 20px;
}

.floor-plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.floor-selector {
  display: flex;
  align-items: center;
  gap: 10px;
}

.floor-selector select {
  padding: 5px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.floor-plan-canvas {
  position: relative;
  border: 2px solid #333;
  background-color: #f9f9f9;
  margin: 20px 0;
}

.unit-rectangle {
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

.unit-rectangle:hover {
  border-color: #007bff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* Status Colors */
.unit-rectangle.occupied {
  background-color: #ffcccc;
}

.unit-rectangle.vacant {
  background-color: #ccffcc;
}

.unit-rectangle.maintenance {
  background-color: #ffffcc;
}

/* Responsive Design */
@media (max-width: 768px) {
  .buildings-grid {
    grid-template-columns: 1fr;
  }
  
  .floor-plan-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .form-row {
    flex-direction: column;
  }
}
```

---

## 📱 **Mobile Optimization**

### **Touch-Friendly Floor Plan**
```jsx
const MobileFloorPlan = ({ floorData, canvasWidth, canvasHeight }) => {
  const [scale, setScale] = useState(1);
  const [panX, setPanX] = useState(0);
  const [panY, setPanY] = useState(0);

  const handleTouchStart = (e) => {
    // Handle touch start for pan/zoom
  };

  const handleTouchMove = (e) => {
    // Handle touch move for panning
  };

  return (
    <div 
      className="mobile-floor-plan"
      style={{
        width: '100%',
        height: '400px',
        overflow: 'hidden',
        touchAction: 'none'
      }}
      onTouchStart={handleTouchStart}
      onTouchMove={handleTouchMove}
    >
      <div
        className="floor-plan-content"
        style={{
          transform: `scale(${scale}) translate(${panX}px, ${panY}px)`,
          transformOrigin: '0 0'
        }}
      >
        <FloorPlanCanvas 
          floorData={floorData}
          canvasWidth={canvasWidth}
          canvasHeight={canvasHeight}
        />
      </div>
    </div>
  );
};
```

---

## 🔄 **State Management**

### **Redux Store Structure**
```javascript
// Redux store for building management
const initialState = {
  buildings: {
    list: [],
    loading: false,
    error: null,
    selectedBuilding: null
  },
  floorPlans: {
    data: {},
    loading: false,
    error: null
  },
  households: {
    list: [],
    loading: false,
    error: null
  }
};

// Redux actions
const buildingActions = {
  fetchBuildings: () => ({ type: 'FETCH_BUILDINGS_REQUEST' }),
  fetchBuildingsSuccess: (buildings) => ({ 
    type: 'FETCH_BUILDINGS_SUCCESS', 
    payload: buildings 
  }),
  fetchBuildingsError: (error) => ({ 
    type: 'FETCH_BUILDINGS_ERROR', 
    payload: error 
  }),
  
  fetchFloorPlan: (buildingId) => ({ 
    type: 'FETCH_FLOOR_PLAN_REQUEST', 
    payload: buildingId 
  }),
  fetchFloorPlanSuccess: (buildingId, floorPlan) => ({ 
    type: 'FETCH_FLOOR_PLAN_SUCCESS', 
    payload: { buildingId, floorPlan }
  })
};
```

---

## 🧪 **Testing Examples**

### **Unit Tests**
```javascript
import { render, screen, fireEvent } from '@testing-library/react';
import { BuildingCard } from './BuildingCard';

describe('BuildingCard', () => {
  const mockBuilding = {
    building_id: 1,
    name: 'Test Building',
    address: '123 Test St',
    total_floors: 5,
    total_units_per_floor: 4,
    total_households: 20,
    is_active: true
  };

  test('renders building information', () => {
    render(<BuildingCard building={mockBuilding} />);
    
    expect(screen.getByText('Test Building')).toBeInTheDocument();
    expect(screen.getByText('123 Test St')).toBeInTheDocument();
    expect(screen.getByText('Floors: 5')).toBeInTheDocument();
  });

  test('calls onViewFloorPlan when button clicked', () => {
    const mockOnClick = jest.fn();
    render(<BuildingCard building={mockBuilding} onViewFloorPlan={mockOnClick} />);
    
    fireEvent.click(screen.getByText('View Floor Plan'));
    expect(mockOnClick).toHaveBeenCalledTimes(1);
  });
});
```

---

## 🚀 **Deployment Checklist**

### **Pre-Deployment**
- [ ] Test all API endpoints
- [ ] Verify authentication flow
- [ ] Test floor plan rendering
- [ ] Check mobile responsiveness
- [ ] Validate error handling

### **Production Considerations**
- [ ] Set up error monitoring (Sentry)
- [ ] Configure API base URL for production
- [ ] Implement loading states
- [ ] Add offline handling
- [ ] Set up analytics tracking

---

## 📚 **Additional Resources**

- [2D Floor Plan Design](./FLOOR_PLAN_2D_DESIGN.md)
- [Building Management API](./BUILDING_MANAGEMENT_API.md)
- [Authentication Guide](./AUTHENTICATION_GUIDE.md)

---

**This guide provides everything needed to implement building management features with the simplified 2D floor plan system! 🎨✨**

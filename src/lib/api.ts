// // API utilities for Smart Pilgrim Queue Management System
// // Structured to work with Flask backend, using mock data for demo

// export interface User {
//   id: string;
//   name: string;
//   phone: string;
//   idProof: string;
// }

// export interface Token {
//   id: string;
//   userId: string;
//   slotTime: string;
//   status: 'upcoming' | 'checked-in' | 'completed';
//   qrCode: string;
//   createdAt: string;
// }

export interface Token {
  id: string;
  userId: string;
  slotTime: string;
  status: 'upcoming' | 'checked-in' | 'completed';
  qrCode: string;
  createdAt: string;
  memberCount?: number;
}

export interface CrowdStatus {
  gate1: {
    count: number;
    level: 'low' | 'medium' | 'high';
    waitTime: number;
  };
  gate2: {
    count: number;
    level: 'low' | 'medium' | 'high';
    waitTime: number;
  };
  hall: {
    count: number;
    level: 'low' | 'medium' | 'high';
    waitTime: number;
  };
  sanctum: {
    count: number;
    level: 'low' | 'medium' | 'high';
    waitTime: number;
  };
  overall: 'low' | 'medium' | 'high';
  lastUpdated: string;
}

export interface TokenStats {
  totalBooked: number;
  todayBooked: number;
  available: number;
  checkedIn: number;
  completed: number;
  upcoming: number;
  timestamp: string;
}

// export interface TokenStats {
//   totalBooked: number;
//   available: number;
//   checkedIn: number;
//   completed: number;
//   upcoming: number;
// }

export interface WaitTimeForecast {
  time: string;
  predicted: number;  // Wait time in minutes
  current: number;    // Current wait time in minutes
}

// // Mock data
// const mockTokens: Token[] = [
//   {
//     id: 'T001',
//     userId: 'U001',
//     slotTime: '2024-01-15T10:00:00Z',
//     status: 'upcoming',
//     qrCode: 'QR123456789',
//     createdAt: '2024-01-14T15:30:00Z'
//   },
//   {
//     id: 'T002',
//     userId: 'U001',
//     slotTime: '2024-01-14T14:00:00Z',
//     status: 'completed',
//     qrCode: 'QR987654321',
//     createdAt: '2024-01-13T12:00:00Z'
//   }
// ];

// const mockCrowdStatus: CrowdStatus = {
//   gate1: { count: 45, level: 'medium', waitTime: 20 },
//   gate2: { count: 25, level: 'low', waitTime: 10 },
//   hall: { count: 80, level: 'high', waitTime: 35 },
//   sanctum: { count: 15, level: 'low', waitTime: 5 },
//   overall: 'medium',
//   lastUpdated: new Date().toISOString()
// };

// const mockForecast: WaitTimeForecast[] = [
//   { time: '09:00', predicted: 30, current: 25 },
//   { time: '10:00', predicted: 45, current: 40 },
//   { time: '11:00', predicted: 60, current: 55 },
//   { time: '12:00', predicted: 35, current: 30 },
//   { time: '13:00', predicted: 50, current: 45 },
//   { time: '14:00', predicted: 25, current: 20 },
//   { time: '15:00', predicted: 40, current: 35 },
// ];

// // API functions (mock implementations)
// const API_BASE = 'http://localhost:5000/api'; // Will point to Flask backend

// export const api = {
//   // Pilgrim APIs
//   async bookToken(data: { name: string; phone: string; idProof: string; slotTime: string }) {
//     // Mock API call - replace with actual Flask endpoint
//     await new Promise(resolve => setTimeout(resolve, 1000));
//     const newToken: Token = {
//       id: `T${Date.now()}`,
//       userId: `U${Date.now()}`,
//       slotTime: data.slotTime,
//       status: 'upcoming',
//       qrCode: `QR${Math.random().toString(36).substring(2, 15)}`,
//       createdAt: new Date().toISOString()
//     };
//     return { token: newToken, success: true };
//   },

//   async getMyTokens(phone: string): Promise<Token[]> {
//     // Mock API call - replace with: GET /my-tokens/${phone}
//     await new Promise(resolve => setTimeout(resolve, 500));
//     return mockTokens;
//   },

//   async checkInToken(tokenId: string) {
//     // Mock API call - replace with: POST /check-in/${tokenId}
//     await new Promise(resolve => setTimeout(resolve, 800));
//     return { success: true };
//   },

//   async getCrowdStatus(): Promise<CrowdStatus> {
//     // Mock API call - replace with: GET /crowd-status
//     await new Promise(resolve => setTimeout(resolve, 300));
//     return mockCrowdStatus;
//   },

//   async getForecast(): Promise<WaitTimeForecast[]> {
//     // Mock API call - replace with: GET /forecast
//     await new Promise(resolve => setTimeout(resolve, 600));
//     return mockForecast;
//   },

//   // Authority APIs
//   async adminLogin(username: string, password: string) {
//     // Mock API call - replace with: POST /admin/login
//     await new Promise(resolve => setTimeout(resolve, 1000));
//     if (username === 'admin' && password === 'temple123') {
//       return { success: true, token: 'mock-jwt-token' };
//     }
//     throw new Error('Invalid credentials');
//   },

//   async getTokenStats(): Promise<TokenStats> {
//     // Mock API call - replace with: GET /token-stats
//     await new Promise(resolve => setTimeout(resolve, 400));
//     return {
//       totalBooked: 156,
//       available: 44,
//       checkedIn: 23,
//       completed: 89,
//       upcoming: 44
//     };
//   },

//   // Notifications
//   async getAlerts() {
//     // Mock notification system - replace with Firebase/Twilio
//     await new Promise(resolve => setTimeout(resolve, 200));
//     return [
//       {
//         id: '1',
//         message: 'Your darshan slot is in 15 minutes',
//         type: 'reminder' as const,
//         timestamp: new Date(Date.now() - 5 * 60 * 1000).toISOString()
//       },
//       {
//         id: '2', 
//         message: 'Gate 2 has shorter wait times',
//         type: 'suggestion' as const,
//         timestamp: new Date(Date.now() - 10 * 60 * 1000).toISOString()
//       }
//     ];
//   }
// };

// API utilities for Smart Pilgrim Queue Management System
// Now fully integrated with Flask backend

// Helper to get stored token
const getAuthToken = () => localStorage.getItem("authToken");

// Backend base URL
const API_BASE = 'http://localhost:5000/api';

export const api = {
  // Pilgrim APIs
  async bookToken(data: { 
    name: string; 
    phone: string; 
    email?: string; 
    idProof: string; 
    slotTime: string; 
    memberCount: number;
    darshanType: string;
    preferredDate: string;
    speciallyAbled?: boolean;
  }) {
    const response = await fetch(`${API_BASE}/book-token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Failed to book token: ${errorText}`);
    }

    return response.json();
  },

  async getMyTokens(phone: string) {
    const response = await fetch(`${API_BASE}/my-tokens/${phone}`);
    if (!response.ok) throw new Error('Failed to fetch tokens');
    return response.json();
  },

  async checkInToken(tokenId: string) {
    const response = await fetch(`${API_BASE}/check-in/${tokenId}`, { method: 'POST' });
    if (!response.ok) throw new Error('Failed to check in token');
    return response.json();
  },

  async getCrowdStatus() {
    const response = await fetch(`${API_BASE}/crowd-status`);
    if (!response.ok) throw new Error('Failed to fetch crowd status');
    return response.json();
  },

  async getForecast(): Promise<WaitTimeForecast[]> {
    const response = await fetch(`${API_BASE}/forecast`);
    if (!response.ok) throw new Error('Failed to fetch forecast');
    return response.json();
  },

  // Authority APIs
  async adminLogin(username: string, password: string) {
    const response = await fetch(`${API_BASE}/admin/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Login failed: ${errorText}`);
    }

    const data = await response.json();
    if (data.token) {
      localStorage.setItem("authToken", data.token); // ✅ save token
    }
    return data;
  },

  async getTokenStats() {
    const token = getAuthToken();
    const response = await fetch(`${API_BASE}/token-stats`, {
      headers: { Authorization: `Bearer ${token}` }, // ✅ added
    });
    if (!response.ok) throw new Error('Failed to fetch token stats');
    return response.json();
  },

  async getDashboardStats() {
    const response = await fetch(`${API_BASE}/dashboard-stats`);
    if (!response.ok) throw new Error('Failed to fetch dashboard stats');
    return response.json();
  },

  async getAlerts() {
    const token = getAuthToken();
    const response = await fetch(`${API_BASE}/alerts`, {
      headers: { Authorization: `Bearer ${token}` }, // ✅ added
    });
    if (!response.ok) throw new Error('Failed to fetch alerts');
    return response.json();
  },

  // Live Crowd Status API
  async getLiveCrowdStatus(): Promise<CrowdStatus> {
    try {
      const response = await fetch('http://localhost:5001/api/crowd-status');
      if (!response.ok) throw new Error('Failed to fetch live crowd status');
      const data = await response.json();
      return data.data;
    } catch (error) {
      console.error('Error fetching live crowd status:', error);
      // Return mock data if API is not available
      return {
        gate1: { count: 0, level: 'low', waitTime: 0 },
        gate2: { count: 0, level: 'low', waitTime: 0 },
        hall: { count: 0, level: 'low', waitTime: 0 },
        sanctum: { count: 0, level: 'low', waitTime: 0 },
        overall: 'low',
        lastUpdated: new Date().toISOString()
      };
    }
  },

  async getLocationStatus(location: string) {
    try {
      const response = await fetch(`http://localhost:5001/api/crowd-status/${location}`);
      if (!response.ok) throw new Error(`Failed to fetch ${location} status`);
      const data = await response.json();
      return data.data;
    } catch (error) {
      console.error(`Error fetching ${location} status:`, error);
      return { count: 0, level: 'low', wait_time: 0, last_updated: new Date().toISOString() };
    }
  },

  async checkCrowdAPIHealth() {
    try {
      const response = await fetch('http://localhost:5001/api/health');
      if (!response.ok) return false;
      const data = await response.json();
      return data.detection_running;
    } catch (error) {
      return false;
    }
  },

  // Heatmap API
  async getHeatmap(location: string) {
    try {
      const response = await fetch(`http://localhost:5001/api/heatmap/${location}`);
      if (!response.ok) throw new Error(`Failed to fetch heatmap for ${location}`);
      const data = await response.json();
      return data.image;
    } catch (error) {
      console.error(`Error fetching heatmap for ${location}:`, error);
      return null;
    }
  },

  async getAllHeatmaps() {
    try {
      const response = await fetch('http://localhost:5001/api/heatmap/all');
      if (!response.ok) throw new Error('Failed to fetch heatmaps');
      const data = await response.json();
      return data.heatmaps;
    } catch (error) {
      console.error('Error fetching heatmaps:', error);
      return {};
    }
  },

  // Admin Heatmap APIs
  async getAdminHeatmapData() {
    try {
      const response = await fetch('/api/admin/heatmap/live', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch admin heatmap data');
      return response.json();
    } catch (error) {
      console.error('Error fetching admin heatmap data:', error);
      throw error;
    }
  },

  async getDensityZones() {
    try {
      const response = await fetch('/api/admin/heatmap/density-zones', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch density zones');
      return response.json();
    } catch (error) {
      console.error('Error fetching density zones:', error);
      throw error;
    }
  },

  // Admin Forecast APIs
  async getCurrentForecast() {
    try {
      const response = await fetch('/api/admin/forecast/current', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch current forecast');
      return response.json();
    } catch (error) {
      console.error('Error fetching current forecast:', error);
      throw error;
    }
  },

  async getWeeklyForecast() {
    try {
      const response = await fetch('/api/admin/forecast/weekly', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch weekly forecast');
      return response.json();
    } catch (error) {
      console.error('Error fetching weekly forecast:', error);
      throw error;
    }
  },

  async getCrowdTrends() {
    try {
      const response = await fetch('/api/admin/forecast/trends', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch crowd trends');
      return response.json();
    } catch (error) {
      console.error('Error fetching crowd trends:', error);
      throw error;
    }
  },

  // Admin Alerts APIs
  async getCrowdAlerts() {
    try {
      const response = await fetch('/api/admin/alerts/crowd', {
        credentials: 'include'
      });
      if (!response.ok) throw new Error('Failed to fetch crowd alerts');
      return response.json();
    } catch (error) {
      console.error('Error fetching crowd alerts:', error);
      throw error;
    }
  },

  // ==================== PARKING APIs ====================
  
  // Get parking availability
  async getParkingAvailability(vehicleType?: string, zoneType?: string) {
    const params = new URLSearchParams();
    if (vehicleType) params.append('vehicle_type', vehicleType);
    if (zoneType) params.append('zone_type', zoneType);
    
    const response = await fetch(`${API_BASE}/parking/availability?${params}`);
    if (!response.ok) throw new Error('Failed to fetch parking availability');
    return response.json();
  },

  // Get parking zones
  async getParkingZones() {
    const response = await fetch(`${API_BASE}/parking/zones`);
    if (!response.ok) throw new Error('Failed to fetch parking zones');
    return response.json();
  },

  // Book parking
  async bookParking(data: {
    phone: string;
    vehicle_number: string;
    vehicle_type: 'two_wheeler' | 'four_wheeler';
    booking_date: string;
    zone_type?: string;
    is_vip?: boolean;
    specially_abled?: boolean;
  }) {
    const response = await fetch(`${API_BASE}/parking/book`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.message || 'Failed to book parking');
    }

    return response.json();
  },

  // ANPR entry
  async anprEntry(data: {
    vehicle_number: string;
    entry_gate?: string;
    confidence_score?: number;
    image_path?: string;
  }) {
    const response = await fetch(`${API_BASE}/parking/entry/anpr`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('ANPR entry failed');
    return response.json();
  },

  // QR entry
  async qrParkingEntry(qrCode: string) {
    const response = await fetch(`${API_BASE}/parking/entry/${qrCode}`);
    if (!response.ok) throw new Error('QR entry failed');
    return response.json();
  },

  // Parking exit
  async parkingExit(data: { vehicle_number?: string; qr_code?: string }) {
    const response = await fetch(`${API_BASE}/parking/exit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Parking exit failed');
    return response.json();
  },

  // Get my parking bookings
  async getMyParkingBookings(phone: string) {
    const response = await fetch(`${API_BASE}/parking/my-bookings?phone=${phone}`);
    if (!response.ok) throw new Error('Failed to fetch parking bookings');
    return response.json();
  },

  // Create parking alert/SOS
  async createParkingAlert(data: {
    alert_type: 'sos' | 'security' | 'fire' | 'medical' | 'maintenance' | 'full';
    description?: string;
    reported_by?: string;
    zone_id?: number;
    slot_id?: number;
    severity?: 'low' | 'medium' | 'high' | 'critical';
  }) {
    const response = await fetch(`${API_BASE}/parking/alert`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Failed to create parking alert');
    return response.json();
  },

  // Get parking alerts
  async getParkingAlerts(status?: string) {
    const params = status ? `?status=${status}` : '';
    const response = await fetch(`${API_BASE}/parking/alerts${params}`);
    if (!response.ok) throw new Error('Failed to fetch parking alerts');
    return response.json();
  },

  // ==================== PARKING ADMIN APIs ====================

  // Get parking dashboard
  async getParkingDashboard() {
    const response = await fetch(`${API_BASE}/admin/parking/dashboard`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch parking dashboard');
    return response.json();
  },

  // Get all parking zones (admin)
  async getAdminParkingZones() {
    const response = await fetch(`${API_BASE}/admin/parking/zones`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch parking zones');
    return response.json();
  },

  // Create parking zone
  async createParkingZone(data: {
    name: string;
    zone_type: string;
    total_slots: number;
    location_description?: string;
    map_coordinates?: string;
  }) {
    const response = await fetch(`${API_BASE}/admin/parking/zones`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Failed to create parking zone');
    return response.json();
  },

  // Update parking zone
  async updateParkingZone(zoneId: number, data: any) {
    const response = await fetch(`${API_BASE}/admin/parking/zones/${zoneId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Failed to update parking zone');
    return response.json();
  },

  // Delete parking zone
  async deleteParkingZone(zoneId: number) {
    const response = await fetch(`${API_BASE}/admin/parking/zones/${zoneId}`, {
      method: 'DELETE',
      credentials: 'include',
    });

    if (!response.ok) throw new Error('Failed to delete parking zone');
    return response.json();
  },

  // Get parking slots
  async getParkingSlots(zoneId?: number) {
    const params = zoneId ? `?zone_id=${zoneId}` : '';
    const response = await fetch(`${API_BASE}/admin/parking/slots${params}`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch parking slots');
    return response.json();
  },

  // Create parking slot
  async createParkingSlot(data: {
    slot_number: string;
    zone_id: number;
    vehicle_type?: string;
    floor_level?: number;
    is_covered?: boolean;
  }) {
    const response = await fetch(`${API_BASE}/admin/parking/slots`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Failed to create parking slot');
    return response.json();
  },

  // Update parking slot
  async updateParkingSlot(slotId: number, data: any) {
    const response = await fetch(`${API_BASE}/admin/parking/slots/${slotId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(data),
    });

    if (!response.ok) throw new Error('Failed to update parking slot');
    return response.json();
  },

  // Get all parking bookings (admin)
  async getAllParkingBookings(filters?: {
    status?: string;
    booking_date?: string;
    zone_id?: number;
    vehicle_number?: string;
  }) {
    const params = new URLSearchParams();
    if (filters?.status) params.append('status', filters.status);
    if (filters?.booking_date) params.append('booking_date', filters.booking_date);
    if (filters?.zone_id) params.append('zone_id', filters.zone_id.toString());
    if (filters?.vehicle_number) params.append('vehicle_number', filters.vehicle_number);

    const response = await fetch(`${API_BASE}/admin/parking/bookings?${params}`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch parking bookings');
    return response.json();
  },

  // Cancel parking booking
  async cancelParkingBooking(bookingId: number) {
    const response = await fetch(`${API_BASE}/admin/parking/bookings/${bookingId}/cancel`, {
      method: 'POST',
      credentials: 'include',
    });

    if (!response.ok) throw new Error('Failed to cancel parking booking');
    return response.json();
  },

  // Get parking analytics
  async getParkingAnalytics(days: number = 7) {
    const response = await fetch(`${API_BASE}/admin/parking/analytics?days=${days}`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch parking analytics');
    return response.json();
  },

  // Get vehicle entry logs
  async getVehicleEntryLogs(filters?: {
    entry_type?: string;
    is_authorized?: boolean;
    limit?: number;
  }) {
    const params = new URLSearchParams();
    if (filters?.entry_type) params.append('entry_type', filters.entry_type);
    if (filters?.is_authorized !== undefined) params.append('is_authorized', filters.is_authorized.toString());
    if (filters?.limit) params.append('limit', filters.limit.toString());

    const response = await fetch(`${API_BASE}/admin/parking/entry-logs?${params}`, {
      credentials: 'include',
    });
    if (!response.ok) throw new Error('Failed to fetch entry logs');
    return response.json();
  },

  // Resolve parking alert
  async resolveParkingAlert(alertId: number) {
    const response = await fetch(`${API_BASE}/admin/parking/alerts/${alertId}/resolve`, {
      method: 'POST',
      credentials: 'include',
    });

    if (!response.ok) throw new Error('Failed to resolve parking alert');
    return response.json();
  },
};

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Car, AlertTriangle, TrendingUp, Users, MapPin, 
  Activity, Clock, DollarSign, BarChart3, RefreshCw 
} from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface DashboardData {
  overview: {
    total_zones: number;
    total_slots: number;
    total_available: number;
    total_occupied: number;
    occupancy_rate: number;
    today_bookings: number;
    active_bookings: number;
    today_revenue: number;
  };
  zone_stats: Array<{
    id: number;
    name: string;
    zone_type: string;
    total_slots: number;
    available_slots: number;
    occupied_slots: number;
    occupancy_rate: number;
  }>;
  alerts: {
    active: number;
    critical: number;
  };
  recent_entries: Array<{
    id: number;
    vehicle_number: string;
    entry_type: string;
    entry_time: string;
    is_authorized: boolean;
  }>;
}

const ParkingAdminDashboard: React.FC = () => {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());

  useEffect(() => {
    fetchDashboardData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/admin/parking/dashboard', {
        credentials: 'include',
      });
      const data = await response.json();
      
      if (data.success) {
        setDashboardData(data.dashboard);
        setLastUpdated(new Date());
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (!dashboardData) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 animate-spin mx-auto mb-4" />
          <p>Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold temple-heading">Parking Management Dashboard</h2>
          <p className="text-muted-foreground">
            Real-time monitoring • Last updated: {lastUpdated.toLocaleTimeString()}
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={fetchDashboardData}
          disabled={isLoading}
        >
          <RefreshCw className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Overview Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Capacity</CardTitle>
            <Car className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardData.overview.total_slots}</div>
            <p className="text-xs text-muted-foreground">
              Across {dashboardData.overview.total_zones} zones
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Available Slots</CardTitle>
            <Activity className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {dashboardData.overview.total_available}
            </div>
            <p className="text-xs text-muted-foreground">
              {dashboardData.overview.occupancy_rate.toFixed(1)}% occupied
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Today's Bookings</CardTitle>
            <Users className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {dashboardData.overview.today_bookings}
            </div>
            <p className="text-xs text-muted-foreground">
              {dashboardData.overview.active_bookings} currently active
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Today's Revenue</CardTitle>
            <DollarSign className="h-4 w-4 text-orange-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              ₹{dashboardData.overview.today_revenue.toFixed(2)}
            </div>
            <p className="text-xs text-muted-foreground">
              From parking fees
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Alerts */}
      {dashboardData.alerts.active > 0 && (
        <Alert variant={dashboardData.alerts.critical > 0 ? 'destructive' : 'default'}>
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            <strong>{dashboardData.alerts.active} Active Alerts</strong>
            {dashboardData.alerts.critical > 0 && (
              <> • {dashboardData.alerts.critical} Critical</>
            )}
            <Button variant="link" className="ml-2 p-0 h-auto" onClick={() => {}}>
              View All →
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {/* Tabs */}
      <Tabs defaultValue="zones" className="space-y-4">
        <TabsList>
          <TabsTrigger value="zones">Zone Status</TabsTrigger>
          <TabsTrigger value="entries">Recent Entries</TabsTrigger>
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>

        {/* Zone Status Tab */}
        <TabsContent value="zones" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {dashboardData.zone_stats.map(zone => (
              <Card key={zone.id}>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-lg">{zone.name}</CardTitle>
                    <Badge variant={zone.available_slots > 0 ? 'default' : 'destructive'}>
                      {zone.zone_type.toUpperCase()}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div>
                      <p className="text-2xl font-bold">{zone.total_slots}</p>
                      <p className="text-xs text-muted-foreground">Total</p>
                    </div>
                    <div>
                      <p className="text-2xl font-bold text-green-600">{zone.available_slots}</p>
                      <p className="text-xs text-muted-foreground">Available</p>
                    </div>
                    <div>
                      <p className="text-2xl font-bold text-red-600">{zone.occupied_slots}</p>
                      <p className="text-xs text-muted-foreground">Occupied</p>
                    </div>
                  </div>

                  <div className="space-y-1">
                    <div className="flex justify-between text-sm">
                      <span>Occupancy</span>
                      <span className="font-semibold">{zone.occupancy_rate.toFixed(1)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full transition-all ${
                          zone.occupancy_rate > 80 ? 'bg-red-500' :
                          zone.occupancy_rate > 50 ? 'bg-yellow-500' : 'bg-green-500'
                        }`}
                        style={{ width: `${zone.occupancy_rate}%` }}
                      />
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        {/* Recent Entries Tab */}
        <TabsContent value="entries" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Recent Vehicle Entries</CardTitle>
              <CardDescription>Last 2 hours of parking entries</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {dashboardData.recent_entries.map(entry => (
                  <div
                    key={entry.id}
                    className="flex items-center justify-between p-3 border rounded-lg"
                  >
                    <div className="flex items-center gap-3">
                      <Car className="w-5 h-5 text-muted-foreground" />
                      <div>
                        <p className="font-semibold">{entry.vehicle_number}</p>
                        <p className="text-xs text-muted-foreground">
                          {new Date(entry.entry_time).toLocaleString()}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{entry.entry_type.toUpperCase()}</Badge>
                      <Badge variant={entry.is_authorized ? 'default' : 'destructive'}>
                        {entry.is_authorized ? 'Authorized' : 'Unauthorized'}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Analytics Tab */}
        <TabsContent value="analytics" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="w-5 h-5" />
                  Occupancy Trends
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-64 flex items-center justify-center text-muted-foreground">
                  <p>Chart visualization would go here</p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5" />
                  Revenue Analysis
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-64 flex items-center justify-center text-muted-foreground">
                  <p>Revenue chart would go here</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default ParkingAdminDashboard;

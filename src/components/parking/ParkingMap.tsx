import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { MapPin, Navigation, Car, AlertCircle, RefreshCw } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface ParkingZone {
  id: number;
  name: string;
  zone_type: string;
  total_slots: number;
  available_slots: number;
  occupancy_rate: number;
  location_description: string;
  map_coordinates: string;
}

interface ParkingSlot {
  id: number;
  slot_number: string;
  zone_name: string;
  status: 'available' | 'occupied' | 'reserved' | 'maintenance';
  vehicle_type: string;
  floor_level: number;
  is_covered: boolean;
}

const ParkingMap: React.FC = () => {
  const [zones, setZones] = useState<ParkingZone[]>([]);
  const [selectedZone, setSelectedZone] = useState<ParkingZone | null>(null);
  const [slots, setSlots] = useState<ParkingSlot[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());

  useEffect(() => {
    fetchParkingData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchParkingData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchParkingData = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/parking/availability');
      const data = await response.json();
      
      if (data.success) {
        setZones(data.zones);
        setLastUpdated(new Date());
      }
    } catch (error) {
      console.error('Failed to fetch parking data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getZoneColor = (occupancyRate: number) => {
    if (occupancyRate >= 90) return 'bg-red-500';
    if (occupancyRate >= 70) return 'bg-orange-500';
    if (occupancyRate >= 50) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  const getZoneIcon = (zoneType: string) => {
    switch (zoneType) {
      case 'vip':
        return '⭐';
      case 'disabled':
        return '♿';
      case 'emergency':
        return '🚨';
      case 'two_wheeler':
        return '🏍️';
      case 'four_wheeler':
        return '🚗';
      default:
        return '🅿️';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'available':
        return 'bg-green-100 text-green-800 border-green-300';
      case 'occupied':
        return 'bg-red-100 text-red-800 border-red-300';
      case 'reserved':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'maintenance':
        return 'bg-gray-100 text-gray-800 border-gray-300';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold temple-heading">Live Parking Map</h2>
          <p className="text-muted-foreground">
            Real-time parking availability • Last updated: {lastUpdated.toLocaleTimeString()}
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={fetchParkingData}
          disabled={isLoading}
        >
          <RefreshCw className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Overall Status */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Total Zones</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{zones.length}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Total Slots</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {zones.reduce((sum, z) => sum + z.total_slots, 0)}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Available</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {zones.reduce((sum, z) => sum + z.available_slots, 0)}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Occupied</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">
              {zones.reduce((sum, z) => sum + (z.total_slots - z.available_slots), 0)}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Parking Zones Map */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {zones.map(zone => (
          <Card
            key={zone.id}
            className={`cursor-pointer transition-all hover:shadow-lg ${
              selectedZone?.id === zone.id ? 'ring-2 ring-orange-500' : ''
            }`}
            onClick={() => setSelectedZone(zone)}
          >
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg flex items-center gap-2">
                  <span className="text-2xl">{getZoneIcon(zone.zone_type)}</span>
                  {zone.name}
                </CardTitle>
                <Badge variant={zone.available_slots > 0 ? 'default' : 'destructive'}>
                  {zone.available_slots > 0 ? 'Available' : 'Full'}
                </Badge>
              </div>
              <CardDescription className="flex items-center gap-1">
                <MapPin className="w-3 h-3" />
                {zone.location_description}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {/* Availability Bar */}
              <div className="space-y-1">
                <div className="flex justify-between text-sm">
                  <span>Available</span>
                  <span className="font-semibold">
                    {zone.available_slots}/{zone.total_slots}
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3">
                  <div
                    className={`h-3 rounded-full transition-all ${getZoneColor(zone.occupancy_rate)}`}
                    style={{ width: `${zone.occupancy_rate}%` }}
                  />
                </div>
                <p className="text-xs text-muted-foreground text-right">
                  {zone.occupancy_rate.toFixed(1)}% occupied
                </p>
              </div>

              {/* Zone Type Badge */}
              <div className="flex gap-2">
                <Badge variant="outline" className="text-xs">
                  {zone.zone_type.replace('_', ' ').toUpperCase()}
                </Badge>
              </div>

              {/* Navigation Button */}
              {zone.map_coordinates && (
                <Button
                  variant="outline"
                  size="sm"
                  className="w-full"
                  onClick={(e) => {
                    e.stopPropagation();
                    // Open in maps app
                    window.open(`https://www.google.com/maps/search/?api=1&query=${zone.map_coordinates}`, '_blank');
                  }}
                >
                  <Navigation className="w-4 h-4 mr-2" />
                  Navigate
                </Button>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Legend */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Legend</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded bg-green-500" />
              <span className="text-sm">0-50% Full</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded bg-yellow-500" />
              <span className="text-sm">50-70% Full</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded bg-orange-500" />
              <span className="text-sm">70-90% Full</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded bg-red-500" />
              <span className="text-sm">90-100% Full</span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Alert for Full Parking */}
      {zones.every(z => z.available_slots === 0) && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            <strong>Parking Full!</strong> All parking zones are currently at capacity. 
            Please check nearby alternative parking locations or try again later.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
};

export default ParkingMap;

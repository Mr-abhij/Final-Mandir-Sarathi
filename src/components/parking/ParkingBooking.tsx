import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { useToast } from '@/hooks/use-toast';
import { Car, Bike, MapPin, Calendar, CreditCard, AlertCircle, CheckCircle } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface ParkingZone {
  id: number;
  name: string;
  zone_type: string;
  total_slots: number;
  available_slots: number;
  occupancy_rate: number;
  location_description: string;
}

interface ParkingBookingData {
  phone: string;
  vehicle_number: string;
  vehicle_type: 'two_wheeler' | 'four_wheeler';
  booking_date: string;
  zone_type?: string;
  is_vip?: boolean;
  specially_abled?: boolean;
}

const ParkingBooking: React.FC = () => {
  const [formData, setFormData] = useState<ParkingBookingData>({
    phone: '',
    vehicle_number: '',
    vehicle_type: 'four_wheeler',
    booking_date: '',
  });
  const [zones, setZones] = useState<ParkingZone[]>([]);
  const [selectedZone, setSelectedZone] = useState<ParkingZone | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [bookingResult, setBookingResult] = useState<any>(null);
  const { toast } = useToast();

  // Fetch parking availability
  useEffect(() => {
    fetchParkingAvailability();
  }, [formData.vehicle_type]);

  const fetchParkingAvailability = async () => {
    try {
      const response = await fetch(
        `http://localhost:5000/api/parking/availability?vehicle_type=${formData.vehicle_type}`
      );
      const data = await response.json();
      
      if (data.success) {
        setZones(data.zones);
      }
    } catch (error) {
      console.error('Failed to fetch parking availability:', error);
    }
  };

  const handleInputChange = (field: keyof ParkingBookingData, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/parking/book', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...formData,
          booking_date: new Date(formData.booking_date).toISOString(),
        }),
      });

      const data = await response.json();

      if (data.success) {
        setBookingResult(data);
        toast({
          title: 'Parking Booked Successfully! 🚗',
          description: `Slot ${data.slot_info.slot_number} in ${data.slot_info.zone_name}`,
        });
      } else {
        toast({
          title: 'Booking Failed',
          description: data.message || 'Please try again',
          variant: 'destructive',
        });
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to book parking',
        variant: 'destructive',
      });
    } finally {
      setIsLoading(false);
    }
  };

  // Show booking confirmation
  if (bookingResult) {
    return (
      <div className="max-w-2xl mx-auto">
        <Card className="temple-card">
          <CardHeader>
            <CardTitle className="temple-heading flex items-center gap-2">
              <CheckCircle className="w-6 h-6 text-green-600" />
              Parking Reserved Successfully
            </CardTitle>
            <CardDescription>Your parking slot has been confirmed</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* QR Code */}
            <div className="flex justify-center">
              <div className="w-48 h-48 bg-white p-4 rounded-lg shadow-lg">
                {bookingResult.qr_code && (
                  <img 
                    src={bookingResult.qr_code} 
                    alt="Parking QR Code" 
                    className="w-full h-full"
                  />
                )}
              </div>
            </div>

            {/* Booking Details */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-muted-foreground">Slot Number</p>
                <p className="font-semibold text-lg">{bookingResult.slot_info.slot_number}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Zone</p>
                <p className="font-semibold text-lg">{bookingResult.slot_info.zone_name}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Floor Level</p>
                <p className="font-semibold">{bookingResult.slot_info.floor_level === 0 ? 'Ground' : `Level ${bookingResult.slot_info.floor_level}`}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Parking Fee</p>
                <p className="font-semibold">₹{bookingResult.booking.parking_fee}</p>
              </div>
              <div className="col-span-2">
                <p className="text-sm text-muted-foreground">Location</p>
                <p className="font-semibold">{bookingResult.slot_info.location}</p>
              </div>
            </div>

            {/* Navigation Info */}
            <Alert>
              <MapPin className="h-4 w-4" />
              <AlertDescription>
                <strong>Directions:</strong> {bookingResult.slot_info.location}
                <br />
                Show this QR code at the parking entrance for automatic entry.
              </AlertDescription>
            </Alert>

            {/* Actions */}
            <div className="flex gap-2">
              <Button
                variant="temple"
                className="flex-1"
                onClick={() => {
                  // Download QR code
                  const link = document.createElement('a');
                  link.href = bookingResult.qr_code;
                  link.download = `parking-${bookingResult.booking.id}.png`;
                  link.click();
                }}
              >
                Download QR Code
              </Button>
              <Button
                variant="outline"
                onClick={() => {
                  setBookingResult(null);
                  setFormData({
                    phone: '',
                    vehicle_number: '',
                    vehicle_type: 'four_wheeler',
                    booking_date: '',
                  });
                }}
              >
                Book Another
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Booking Form
  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Parking Availability Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {zones.map(zone => (
          <Card 
            key={zone.id} 
            className={`cursor-pointer transition-all ${
              zone.available_slots === 0 ? 'opacity-50' : 'hover:shadow-lg'
            }`}
            onClick={() => zone.available_slots > 0 && setSelectedZone(zone)}
          >
            <CardHeader className="pb-3">
              <CardTitle className="text-lg">{zone.name}</CardTitle>
              <CardDescription>{zone.location_description}</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm">Available:</span>
                  <span className="font-semibold">{zone.available_slots}/{zone.total_slots}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      zone.occupancy_rate > 80 ? 'bg-red-500' :
                      zone.occupancy_rate > 50 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${zone.occupancy_rate}%` }}
                  />
                </div>
                <p className="text-xs text-muted-foreground">
                  {zone.occupancy_rate}% occupied
                </p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Booking Form */}
      <Card className="temple-card">
        <CardHeader>
          <CardTitle className="temple-heading flex items-center gap-2">
            <Car className="w-6 h-6" />
            Book Parking Slot
          </CardTitle>
          <CardDescription>
            Reserve your parking spot before arriving at the temple
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Phone Number */}
            <div className="space-y-2">
              <Label htmlFor="phone">Phone Number</Label>
              <Input
                id="phone"
                type="tel"
                placeholder="+91 XXXXX XXXXX"
                value={formData.phone}
                onChange={(e) => handleInputChange('phone', e.target.value)}
                required
              />
            </div>

            {/* Vehicle Number */}
            <div className="space-y-2">
              <Label htmlFor="vehicle_number">Vehicle Number</Label>
              <Input
                id="vehicle_number"
                type="text"
                placeholder="MH 01 AB 1234"
                value={formData.vehicle_number}
                onChange={(e) => handleInputChange('vehicle_number', e.target.value.toUpperCase())}
                required
              />
            </div>

            {/* Vehicle Type */}
            <div className="space-y-2">
              <Label>Vehicle Type</Label>
              <Select 
                value={formData.vehicle_type} 
                onValueChange={(value) => handleInputChange('vehicle_type', value)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="two_wheeler">
                    <div className="flex items-center gap-2">
                      <Bike className="w-4 h-4" />
                      <span>Two Wheeler</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="four_wheeler">
                    <div className="flex items-center gap-2">
                      <Car className="w-4 h-4" />
                      <span>Four Wheeler</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Booking Date */}
            <div className="space-y-2">
              <Label htmlFor="booking_date" className="flex items-center gap-2">
                <Calendar className="w-4 h-4" />
                Booking Date
              </Label>
              <Input
                id="booking_date"
                type="date"
                min={new Date().toISOString().split('T')[0]}
                value={formData.booking_date}
                onChange={(e) => handleInputChange('booking_date', e.target.value)}
                required
              />
            </div>

            {/* Parking Fee Info */}
            <Alert>
              <CreditCard className="h-4 w-4" />
              <AlertDescription>
                <strong>Parking Fee:</strong> ₹{formData.vehicle_type === 'two_wheeler' ? '20' : '50'}
                <br />
                <span className="text-xs text-muted-foreground">
                  Payment can be made at the parking entrance or online
                </span>
              </AlertDescription>
            </Alert>

            {/* Submit Button */}
            <Button
              type="submit"
              variant="temple"
              className="w-full"
              disabled={isLoading}
            >
              {isLoading ? 'Booking...' : 'Reserve Parking Slot 🚗'}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};

export default ParkingBooking;

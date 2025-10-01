import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { useToast } from '@/hooks/use-toast';
import { AlertTriangle, Phone, MapPin, AlertCircle, CheckCircle2 } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface SOSFormData {
  alert_type: 'sos' | 'security' | 'fire' | 'medical' | 'maintenance' | 'full';
  description: string;
  reported_by: string;
  zone_id?: number;
  severity: 'low' | 'medium' | 'high' | 'critical';
}

const ParkingSOSAlert: React.FC = () => {
  const [formData, setFormData] = useState<SOSFormData>({
    alert_type: 'sos',
    description: '',
    reported_by: '',
    severity: 'high',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [alertSent, setAlertSent] = useState(false);
  const { toast } = useToast();

  const alertTypes = [
    { value: 'sos', label: 'SOS Emergency', icon: '🆘', color: 'text-red-600' },
    { value: 'medical', label: 'Medical Emergency', icon: '🏥', color: 'text-red-500' },
    { value: 'fire', label: 'Fire Emergency', icon: '🔥', color: 'text-orange-600' },
    { value: 'security', label: 'Security Issue', icon: '🚨', color: 'text-yellow-600' },
    { value: 'maintenance', label: 'Maintenance Required', icon: '🔧', color: 'text-blue-600' },
    { value: 'full', label: 'Parking Full', icon: '🚫', color: 'text-gray-600' },
  ];

  const severityLevels = [
    { value: 'low', label: 'Low', color: 'bg-blue-100 text-blue-800' },
    { value: 'medium', label: 'Medium', color: 'bg-yellow-100 text-yellow-800' },
    { value: 'high', label: 'High', color: 'bg-orange-100 text-orange-800' },
    { value: 'critical', label: 'Critical', color: 'bg-red-100 text-red-800' },
  ];

  const handleInputChange = (field: keyof SOSFormData, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const response = await fetch('http://localhost:5000/api/parking/alert', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (data.success) {
        setAlertSent(true);
        toast({
          title: 'Alert Sent Successfully! 🚨',
          description: 'Temple authorities have been notified immediately.',
        });

        // Reset form after 3 seconds
        setTimeout(() => {
          setAlertSent(false);
          setFormData({
            alert_type: 'sos',
            description: '',
            reported_by: '',
            severity: 'high',
          });
        }, 3000);
      } else {
        toast({
          title: 'Failed to Send Alert',
          description: data.message || 'Please try again',
          variant: 'destructive',
        });
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to send alert. Please contact staff directly.',
        variant: 'destructive',
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  // Emergency Quick Actions
  const quickEmergency = async (type: 'sos' | 'medical' | 'fire') => {
    setIsSubmitting(true);
    try {
      const response = await fetch('http://localhost:5000/api/parking/alert', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          alert_type: type,
          description: `Quick ${type.toUpperCase()} alert triggered`,
          reported_by: formData.reported_by || 'Anonymous',
          severity: 'critical',
        }),
      });

      const data = await response.json();

      if (data.success) {
        setAlertSent(true);
        toast({
          title: 'Emergency Alert Sent! 🚨',
          description: 'Help is on the way. Stay calm.',
        });
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to send emergency alert',
        variant: 'destructive',
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  if (alertSent) {
    return (
      <div className="max-w-md mx-auto">
        <Card className="temple-card border-green-500">
          <CardHeader>
            <CardTitle className="temple-heading flex items-center gap-2 text-green-600">
              <CheckCircle2 className="w-6 h-6" />
              Alert Sent Successfully
            </CardTitle>
            <CardDescription>Authorities have been notified</CardDescription>
          </CardHeader>
          <CardContent className="text-center space-y-4">
            <div className="w-20 h-20 mx-auto bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle2 className="w-12 h-12 text-green-600" />
            </div>
            <p className="text-lg font-semibold">Help is on the way!</p>
            <p className="text-sm text-muted-foreground">
              Temple security and emergency services have been alerted.
              Please stay at your location if safe to do so.
            </p>
            <Alert>
              <Phone className="h-4 w-4" />
              <AlertDescription>
                <strong>Emergency Helpline:</strong> +91-XXXX-XXXXXX
              </AlertDescription>
            </Alert>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Quick Emergency Buttons */}
      <Card className="border-red-500 bg-red-50">
        <CardHeader>
          <CardTitle className="text-red-600 flex items-center gap-2">
            <AlertTriangle className="w-6 h-6" />
            Emergency Quick Actions
          </CardTitle>
          <CardDescription>
            For immediate emergencies, use these quick action buttons
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button
              variant="destructive"
              size="lg"
              className="h-20 text-lg"
              onClick={() => quickEmergency('sos')}
              disabled={isSubmitting}
            >
              <div className="flex flex-col items-center gap-1">
                <span className="text-2xl">🆘</span>
                <span>SOS Emergency</span>
              </div>
            </Button>
            <Button
              variant="destructive"
              size="lg"
              className="h-20 text-lg"
              onClick={() => quickEmergency('medical')}
              disabled={isSubmitting}
            >
              <div className="flex flex-col items-center gap-1">
                <span className="text-2xl">🏥</span>
                <span>Medical Help</span>
              </div>
            </Button>
            <Button
              variant="destructive"
              size="lg"
              className="h-20 text-lg"
              onClick={() => quickEmergency('fire')}
              disabled={isSubmitting}
            >
              <div className="flex flex-col items-center gap-1">
                <span className="text-2xl">🔥</span>
                <span>Fire Emergency</span>
              </div>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Detailed Alert Form */}
      <Card className="temple-card">
        <CardHeader>
          <CardTitle className="temple-heading flex items-center gap-2">
            <AlertCircle className="w-6 h-6" />
            Report an Issue or Alert
          </CardTitle>
          <CardDescription>
            For non-emergency issues or to provide more details
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Contact Info */}
            <div className="space-y-2">
              <Label htmlFor="reported_by" className="flex items-center gap-2">
                <Phone className="w-4 h-4" />
                Your Phone Number (Optional)
              </Label>
              <Input
                id="reported_by"
                type="tel"
                placeholder="+91 XXXXX XXXXX"
                value={formData.reported_by}
                onChange={(e) => handleInputChange('reported_by', e.target.value)}
              />
              <p className="text-xs text-muted-foreground">
                Helps authorities contact you for updates
              </p>
            </div>

            {/* Alert Type */}
            <div className="space-y-2">
              <Label>Alert Type</Label>
              <Select 
                value={formData.alert_type} 
                onValueChange={(value) => handleInputChange('alert_type', value)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {alertTypes.map(type => (
                    <SelectItem key={type.value} value={type.value}>
                      <div className="flex items-center gap-2">
                        <span>{type.icon}</span>
                        <span className={type.color}>{type.label}</span>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Severity */}
            <div className="space-y-2">
              <Label>Severity Level</Label>
              <Select 
                value={formData.severity} 
                onValueChange={(value) => handleInputChange('severity', value)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {severityLevels.map(level => (
                    <SelectItem key={level.value} value={level.value}>
                      <span className={`px-2 py-1 rounded ${level.color}`}>
                        {level.label}
                      </span>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Description */}
            <div className="space-y-2">
              <Label htmlFor="description">
                Description
              </Label>
              <Textarea
                id="description"
                placeholder="Please describe the issue or emergency in detail..."
                value={formData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                rows={4}
                required
              />
            </div>

            {/* Submit Button */}
            <Button
              type="submit"
              variant="destructive"
              className="w-full"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Sending Alert...' : 'Send Alert to Authorities 🚨'}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Emergency Contact Info */}
      <Alert>
        <Phone className="h-4 w-4" />
        <AlertDescription>
          <strong>Emergency Helpline:</strong> +91-XXXX-XXXXXX
          <br />
          <strong>Temple Security:</strong> +91-XXXX-XXXXXX
          <br />
          <span className="text-xs text-muted-foreground">
            Available 24/7 for immediate assistance
          </span>
        </AlertDescription>
      </Alert>
    </div>
  );
};

export default ParkingSOSAlert;

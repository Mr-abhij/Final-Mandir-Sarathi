import React from 'react';
import Navigation from '@/components/layout/Navigation';
import ParkingAdminDashboard from '@/components/parking/ParkingAdminDashboard';

const ParkingAdminPage: React.FC = () => {
  return (
    <div className="min-h-screen p-4">
      <div className="max-w-7xl mx-auto grid lg:grid-cols-4 gap-6">
        <div className="lg:col-span-1">
          <Navigation userType="authority" />
        </div>
        <div className="lg:col-span-3">
          <ParkingAdminDashboard />
        </div>
      </div>
    </div>
  );
};

export default ParkingAdminPage;

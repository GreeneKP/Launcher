"""
Earth model with geographic data and launch site management.
"""

import numpy as np
from typing import Tuple, List, Dict
import os


class EarthModel:
    """Represents Earth as a sphere with topographic data."""
    
    # Earth parameters
    EARTH_RADIUS = 6371000.0  # meters (mean radius)
    EQUATORIAL_RADIUS = 6378137.0
    POLAR_RADIUS = 6356752.3
    
    def __init__(self):
        """Initialize Earth model."""
        self.launch_site_latitude = 0.0
        self.launch_site_longitude = 0.0
        self.launch_site_altitude = 0.0
        self.predefined_sites = self._init_launch_sites()
    
    @staticmethod
    def _init_launch_sites() -> Dict[str, Dict[str, float]]:
        """
        Initialize predefined launch sites.
        
        Returns:
            Dictionary of launch sites with coordinates and altitude
        """
        return {
            'Kennedy Space Center': {
                'latitude': 28.5721,
                'longitude': -80.6465,
                'altitude': 0.0,
            },
            'SpaceX Boca Chica': {
                'latitude': 25.9973,
                'longitude': -97.1569,
                'altitude': 5.0,
            },
            'Plesetsk Cosmodrome': {
                'latitude': 62.9647,
                'longitude': 40.7314,
                'altitude': 140.0,
            },
            'Vandenberg SFB': {
                'latitude': 34.7465,
                'longitude': -120.5755,
                'altitude': 370.0,
            },
            'Guiana Space Centre': {
                'latitude': 5.2389,
                'longitude': -52.7654,
                'altitude': 80.0,
            },
            'Tanegashima Space Center': {
                'latitude': 30.3971,
                'longitude': 131.0115,
                'altitude': 50.0,
            },
        }
    
    def set_launch_site(self, latitude: float, longitude: float, altitude: float = 0.0):
        """
        Set launch site coordinates.
        
        Args:
            latitude: Latitude in degrees (-90 to 90)
            longitude: Longitude in degrees (-180 to 180)
            altitude: Altitude in meters (default 0)
        """
        self.launch_site_latitude = np.clip(latitude, -90, 90)
        self.launch_site_longitude = ((longitude + 180) % 360) - 180
        self.launch_site_altitude = max(0, altitude)
    
    def get_launch_site(self) -> Tuple[float, float, float]:
        """
        Get current launch site.
        
        Returns:
            Tuple of (latitude, longitude, altitude)
        """
        return (self.launch_site_latitude, self.launch_site_longitude, 
                self.launch_site_altitude)
    
    @staticmethod
    def lat_lon_to_cartesian(latitude: float, longitude: float, 
                            altitude: float = 0.0) -> Tuple[float, float, float]:
        """
        Convert latitude, longitude, altitude to Cartesian coordinates.
        
        Args:
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            altitude: Altitude in meters (default 0)
            
        Returns:
            Tuple of (x, y, z) in meters
        """
        lat_rad = np.radians(latitude)
        lon_rad = np.radians(longitude)
        
        # Account for Earth's oblate spheroid
        a = EarthModel.EQUATORIAL_RADIUS
        b = EarthModel.POLAR_RADIUS
        e2 = 1 - (b/a)**2
        
        N = a / np.sqrt(1 - e2 * np.sin(lat_rad)**2)
        
        x = (N + altitude) * np.cos(lat_rad) * np.cos(lon_rad)
        y = (N + altitude) * np.cos(lat_rad) * np.sin(lon_rad)
        z = (N * (1 - e2) + altitude) * np.sin(lat_rad)
        
        return x, y, z
    
    @staticmethod
    def cartesian_to_lat_lon(x: float, y: float, z: float) -> Tuple[float, float, float]:
        """
        Convert Cartesian coordinates to latitude, longitude, altitude.
        
        Args:
            x, y, z: Cartesian coordinates in meters
            
        Returns:
            Tuple of (latitude, longitude, altitude)
        """
        longitude = np.degrees(np.arctan2(y, x))
        
        p = np.sqrt(x**2 + y**2)
        a = EarthModel.EQUATORIAL_RADIUS
        b = EarthModel.POLAR_RADIUS
        e2 = 1 - (b/a)**2
        
        # Iterative calculation for latitude
        latitude = np.arctan2(z, p * (1 - e2))
        for _ in range(5):
            N = a / np.sqrt(1 - e2 * np.sin(latitude)**2)
            latitude = np.arctan2(z + e2 * N * np.sin(latitude), p)
        
        latitude = np.degrees(latitude)
        
        N = a / np.sqrt(1 - e2 * np.sin(np.radians(latitude))**2)
        altitude = p / np.cos(np.radians(latitude)) - N
        
        return latitude, longitude, altitude
    
    def get_launch_site_cartesian(self) -> Tuple[float, float, float]:
        """
        Get launch site in Cartesian coordinates.
        
        Returns:
            Tuple of (x, y, z) in meters
        """
        return self.lat_lon_to_cartesian(
            self.launch_site_latitude,
            self.launch_site_longitude,
            self.launch_site_altitude
        )
    
    @staticmethod
    def generate_sphere_mesh(radius: float = EARTH_RADIUS, 
                           resolution: int = 100) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Generate a sphere mesh for visualization.
        
        Args:
            radius: Radius of sphere in meters
            resolution: Mesh resolution (higher = finer)
            
        Returns:
            Tuple of (x, y, z) arrays for mesh vertices
        """
        u = np.linspace(0, 2 * np.pi, resolution)
        v = np.linspace(0, np.pi, resolution // 2)
        x = radius * np.outer(np.cos(u), np.sin(v))
        y = radius * np.outer(np.sin(u), np.sin(v))
        z = radius * np.outer(np.ones(np.size(u)), np.cos(v))
        
        return x, y, z
    
    def get_predefined_sites(self) -> Dict[str, Dict[str, float]]:
        """Get predefined launch sites."""
        return self.predefined_sites

"""
Core orbital mechanics calculations for launch and transfer orbit analysis.
Includes delta-V calculations, Hohmann transfers, and Lambert solutions.
"""

import numpy as np
from scipy.optimize import fsolve, minimize_scalar
from typing import Tuple, Dict


class OrbitalMechanics:
    """Handles orbital mechanics calculations."""
    
    # Standard gravitational parameter for Earth (m^3/s^2)
    MU_EARTH = 3.986004418e14
    
    # Earth's equatorial radius (m)
    EARTH_RADIUS = 6378137.0
    
    # Earth's rotation rate (rad/s)
    EARTH_ROTATION = 7.2921150e-5
    
    def __init__(self):
        """Initialize orbital mechanics calculator."""
        pass
    
    @staticmethod
    def circular_orbit_velocity(altitude_m: float) -> float:
        """
        Calculate velocity for circular orbit at given altitude.
        
        Args:
            altitude_m: Altitude in meters above surface
            
        Returns:
            Orbital velocity in m/s
        """
        r = OrbitalMechanics.EARTH_RADIUS + altitude_m
        return np.sqrt(OrbitalMechanics.MU_EARTH / r)
    
    @staticmethod
    def surface_velocity_component(latitude_deg: float, 
                                   launch_azimuth_deg: float) -> Tuple[float, float, float]:
        """
        Calculate velocity contribution from Earth's rotation at launch site.
        
        Args:
            latitude_deg: Launch site latitude in degrees
            launch_azimuth_deg: Launch azimuth in degrees (0=North, 90=East)
            
        Returns:
            Tuple of (velocity_mag, v_east, v_north) in m/s
        """
        latitude_rad = np.radians(latitude_deg)
        launch_azimuth_rad = np.radians(launch_azimuth_deg)
        
        # Radius at latitude
        r_at_lat = OrbitalMechanics.EARTH_RADIUS * np.cos(latitude_rad)
        
        # Velocity from Earth rotation (tangential, eastward)
        v_tangential = OrbitalMechanics.EARTH_ROTATION * r_at_lat
        
        # Velocity components in launch frame
        v_east = v_tangential * np.sin(launch_azimuth_rad)
        v_north = v_tangential * np.cos(launch_azimuth_rad)
        v_up = 0.0
        
        velocity_mag = np.sqrt(v_east**2 + v_north**2 + v_up**2)
        
        return velocity_mag, v_east, v_north
    
    @staticmethod
    def required_delta_v_to_orbit(target_altitude_m: float,
                                  target_inclination_deg: float,
                                  launch_latitude_deg: float,
                                  launch_altitude_m: float = 0.0,
                                  launch_azimuth_deg: float = 90.0) -> Dict[str, float]:
        """
        Calculate delta-V required to reach target orbit from launch site.
        
        Args:
            target_altitude_m: Target orbital altitude in meters
            target_inclination_deg: Target inclination in degrees
            launch_latitude_deg: Launch site latitude in degrees
            launch_altitude_m: Launch site altitude in meters (default 0)
            launch_azimuth_deg: Launch azimuth in degrees (0=North, 90=East, default 90)
            
        Returns:
            Dictionary with delta-V components
        """
        # Orbital velocity at target altitude
        v_orbit = OrbitalMechanics.circular_orbit_velocity(target_altitude_m)
        
        # Earth rotation velocity component
        v_earth, v_east, v_north = OrbitalMechanics.surface_velocity_component(
            launch_latitude_deg, launch_azimuth_deg
        )
        
        # Account for launch inclination constraint
        min_inclination = abs(launch_latitude_deg)
        actual_inclination = max(target_inclination_deg, min_inclination)
        
        # Simplified delta-V model (Tsiolkovsky-based)
        # This is a reduced model - full precision would use Lambert's solution
        if target_inclination_deg < abs(launch_latitude_deg):
            # Can't go to lower inclination than latitude
            actual_inclination = abs(launch_latitude_deg)
        else:
            actual_inclination = target_inclination_deg
        
        # Gravitational losses (approximately 1.5-2% of delta-V)
        gravity_loss_factor = 0.98
        
        # Basic delta-V (from surface to orbital velocity)
        # This doesn't account for atmospheric drag (add ~1-2 km/s)
        delta_v_basic = v_orbit
        
        # Inclination change penalty (approximate)
        if actual_inclination > abs(launch_latitude_deg):
            inclination_penalty = v_orbit * (1.0 - np.cos(
                np.radians(actual_inclination - abs(launch_latitude_deg))
            )) * 0.3
        else:
            inclination_penalty = 0.0
        
        # Velocity gained from Earth rotation (eastward launch only)
        velocity_from_rotation = v_east if launch_azimuth_deg == 90.0 else 0.0
        
        total_delta_v = (delta_v_basic + inclination_penalty - velocity_from_rotation) * gravity_loss_factor
        
        return {
            'total_delta_v': max(0, total_delta_v),
            'orbital_velocity': v_orbit,
            'gravity_losses': delta_v_basic * (1 - gravity_loss_factor),
            'inclination_penalty': inclination_penalty,
            'rotation_benefit': velocity_from_rotation,
            'actual_inclination': actual_inclination,
        }
    
    @staticmethod
    def hohmann_transfer_delta_v(r1_m: float, r2_m: float) -> Tuple[float, float, float]:
        """
        Calculate delta-V for Hohmann transfer orbit.
        
        Args:
            r1_m: Initial orbit radius in meters
            r2_m: Final orbit radius in meters
            
        Returns:
            Tuple of (delta_v1, delta_v2, total_delta_v) in m/s
        """
        mu = OrbitalMechanics.MU_EARTH
        
        v1 = np.sqrt(mu / r1_m)
        v2 = np.sqrt(mu / r2_m)
        
        # Transfer orbit semi-major axis
        a_transfer = (r1_m + r2_m) / 2.0
        
        # Velocities at transfer orbit periapsis and apoapsis
        v_periapsis = np.sqrt(mu * (2.0/r1_m - 1.0/a_transfer))
        v_apoapsis = np.sqrt(mu * (2.0/r2_m - 1.0/a_transfer))
        
        delta_v1 = v_periapsis - v1
        delta_v2 = v2 - v_apoapsis
        
        total_delta_v = abs(delta_v1) + abs(delta_v2)
        
        return delta_v1, delta_v2, total_delta_v
    
    @staticmethod
    def altitude_to_radius(altitude_m: float) -> float:
        """Convert altitude to orbital radius."""
        return OrbitalMechanics.EARTH_RADIUS + altitude_m
    
    @staticmethod
    def radius_to_altitude(radius_m: float) -> float:
        """Convert orbital radius to altitude."""
        return radius_m - OrbitalMechanics.EARTH_RADIUS
    
    @staticmethod
    def orbital_period(semi_major_axis_m: float) -> float:
        """
        Calculate orbital period using Kepler's third law.
        
        Args:
            semi_major_axis_m: Semi-major axis in meters
            
        Returns:
            Orbital period in seconds
        """
        return 2 * np.pi * np.sqrt(semi_major_axis_m**3 / OrbitalMechanics.MU_EARTH)

"""GPIO controller for relay management with mock mode support"""
import logging
from typing import Dict, Optional
from datetime import datetime

from app.core.config import settings


logger = logging.getLogger(__name__)


class GPIOController:
    """
    GPIO controller that works in both mock and real modes.
    Mock mode logs actions without touching actual GPIO pins.
    Real mode uses gpiozero for actual relay control.
    """
    
    def __init__(self, mock_mode: bool = None):
        """
        Initialize GPIO controller
        
        Args:
            mock_mode: Override for mock mode. If None, uses settings.GPIO_MOCK_MODE
        """
        self.mock_mode = mock_mode if mock_mode is not None else settings.GPIO_MOCK_MODE
        self.active_zones: Dict[int, datetime] = {}  # pin -> start_time
        self.devices = {}  # pin -> OutputDevice (only in real mode)
        
        if self.mock_mode:
            logger.info("[MOCK] GPIO Controller initialized in MOCK mode")
        else:
            logger.info("[REAL] GPIO Controller initialized in REAL mode")
            try:
                from gpiozero import OutputDevice
                self.OutputDevice = OutputDevice
            except ImportError:
                logger.error("gpiozero not available - falling back to mock mode")
                self.mock_mode = True
    
    def turn_on(self, pin: int, zone_id: int, zone_name: str) -> bool:
        """
        Turn on relay for a specific GPIO pin
        
        Args:
            pin: GPIO pin number
            zone_id: ID of the zone
            zone_name: Name of the zone for logging
            
        Returns:
            True if successful, False otherwise
        """
        if pin in self.active_zones:
            logger.warning(f"[X] Pin {pin} (Zone {zone_id}: {zone_name}) is already active")
            return False
        
        # Safety check: only one zone at a time
        if len(self.active_zones) > 0:
            active_pins = list(self.active_zones.keys())
            logger.warning(
                f"[X] Cannot start zone {zone_id} - another zone is already running on pin(s): {active_pins}"
            )
            return False
        
        if self.mock_mode:
            # Mock mode - just log the action
            logger.info(f"[MOCK] Turning ON pin {pin} (Zone {zone_id}: {zone_name})")
            self.active_zones[pin] = datetime.now()
            return True
        else:
            # Real mode - actually control the GPIO
            try:
                if pin not in self.devices:
                    self.devices[pin] = self.OutputDevice(pin, active_high=True, initial_value=False)
                
                self.devices[pin].on()
                self.active_zones[pin] = datetime.now()
                logger.info(f"[OK] Turned ON pin {pin} (Zone {zone_id}: {zone_name})")
                return True
            except Exception as e:
                logger.error(f"[ERROR] Error turning on pin {pin}: {e}")
                return False
    
    def turn_off(self, pin: int, zone_id: int, zone_name: str) -> bool:
        """
        Turn off relay for a specific GPIO pin
        
        Args:
            pin: GPIO pin number
            zone_id: ID of the zone
            zone_name: Name of the zone for logging
            
        Returns:
            True if successful, False otherwise
        """
        if pin not in self.active_zones:
            logger.warning(f"[WARN] Pin {pin} (Zone {zone_id}: {zone_name}) is not currently active")
            return False
        
        if self.mock_mode:
            # Mock mode - just log the action
            start_time = self.active_zones[pin]
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(
                f"[MOCK] Turning OFF pin {pin} (Zone {zone_id}: {zone_name}) - ran for {duration:.1f}s"
            )
            del self.active_zones[pin]
            return True
        else:
            # Real mode - actually control the GPIO
            try:
                if pin in self.devices:
                    self.devices[pin].off()
                
                start_time = self.active_zones[pin]
                duration = (datetime.now() - start_time).total_seconds()
                del self.active_zones[pin]
                
                logger.info(
                    f"[OK] Turned OFF pin {pin} (Zone {zone_id}: {zone_name}) - ran for {duration:.1f}s"
                )
                return True
            except Exception as e:
                logger.error(f"[ERROR] Error turning off pin {pin}: {e}")
                return False
    
    def is_active(self, pin: int) -> bool:
        """Check if a pin is currently active"""
        return pin in self.active_zones
    
    def get_active_zones(self) -> Dict[int, datetime]:
        """Get all currently active zones"""
        return self.active_zones.copy()
    
    def emergency_stop(self) -> None:
        """Emergency stop - turn off all active zones"""
        logger.warning("[EMERGENCY] Turning off all zones")
        
        active_pins = list(self.active_zones.keys())
        for pin in active_pins:
            if self.mock_mode:
                logger.info(f"[STOP] MOCK: Emergency stop pin {pin}")
                del self.active_zones[pin]
            else:
                try:
                    if pin in self.devices:
                        self.devices[pin].off()
                    del self.active_zones[pin]
                    logger.info(f"[STOP] Emergency stopped pin {pin}")
                except Exception as e:
                    logger.error(f"[ERROR] Error during emergency stop of pin {pin}: {e}")
    
    def cleanup(self) -> None:
        """Clean up GPIO resources"""
        logger.info("[CLEANUP] Cleaning up GPIO controller")
        self.emergency_stop()
        
        if not self.mock_mode:
            for pin, device in self.devices.items():
                try:
                    device.close()
                except Exception as e:
                    logger.error(f"Error closing device on pin {pin}: {e}")
            self.devices.clear()


# Global GPIO controller instance
gpio_controller = GPIOController()

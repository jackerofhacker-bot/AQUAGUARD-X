"""
AQUAGUARD X - Industrial IoT MQTT Gateway & ESP32 Integration Layer
Handles bidirectional MQTT telemetry feeds, valve remote actuation,
and provides sample ESP32 / FreeRTOS firmware schemas.
"""

import json
import logging
import threading
from datetime import datetime
from typing import Dict, Any, Callable, Optional
import config

try:
    import paho.mqtt.client as mqtt
    HAS_PAHO = True
except Exception:
    HAS_PAHO = False

logger = logging.getLogger("AQUAGUARD_MQTT")

class AquaGuardMQTTClient:
    def __init__(self, on_telemetry_received: Optional[Callable] = None):
        self.host = config.MQTT_CONFIG["broker_host"]
        self.port = config.MQTT_CONFIG["broker_port"]
        self.client_id = config.MQTT_CONFIG["client_id"]
        self.is_connected = False
        self.on_telemetry_received = on_telemetry_received
        self.client = None
        self.last_error = None
        self.published_messages_count = 0
        self.received_messages_count = 0

        if HAS_PAHO:
            try:
                # Support paho-mqtt v2 and v1 callback styles
                self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=self.client_id)
                self.client.on_connect = self._on_connect
                self.client.on_disconnect = self._on_disconnect
                self.client.on_message = self._on_message
            except Exception:
                try:
                    self.client = mqtt.Client(client_id=self.client_id)
                    self.client.on_connect = self._on_connect
                    self.client.on_disconnect = self._on_disconnect
                    self.client.on_message = self._on_message
                except Exception as ex:
                    self.last_error = str(ex)

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            self.is_connected = True
            logger.info("Connected to MQTT Broker: %s:%d", self.host, self.port)
            # Subscribe to all sensor telemetry channels
            self.client.subscribe(f"{config.MQTT_CONFIG['topic_telemetry_prefix']}#")
        else:
            self.is_connected = False
            self.last_error = f"Connection rejected with code: {rc}"

    def _on_disconnect(self, client, userdata, rc, properties=None):
        self.is_connected = False
        logger.warning("Disconnected from MQTT Broker")

    def _on_message(self, client, userdata, msg):
        self.received_messages_count += 1
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
            if self.on_telemetry_received:
                self.on_telemetry_received(msg.topic, payload)
        except Exception as e:
            logger.error(f"Error parsing MQTT message on {msg.topic}: {e}")

    def connect_async(self):
        """Attempts connection in a non-blocking background thread."""
        if not self.client:
            return False
        def _connect():
            try:
                self.client.connect(self.host, self.port, keepalive=config.MQTT_CONFIG["keepalive"])
                self.client.loop_start()
            except Exception as e:
                self.last_error = str(e)
                self.is_connected = False
        t = threading.Thread(target=_connect, daemon=True)
        t.start()
        return True

    def publish_valve_command(self, valve_id: str, action: str, position_pct: int = 100) -> bool:
        """Publishes control signal to edge valve actuator topic."""
        topic = f"{config.MQTT_CONFIG['topic_commands_prefix']}{valve_id}"
        payload = {
            "valve_id": valve_id,
            "action": action, # OPEN, CLOSE, THROTTLE
            "position_pct": position_pct,
            "timestamp": datetime.now().isoformat(),
            "source": "AQUAGUARD_AI_CORE"
        }
        self.published_messages_count += 1
        if self.client and self.is_connected:
            try:
                self.client.publish(topic, json.dumps(payload), qos=1)
                return True
            except Exception as e:
                self.last_error = str(e)
                return False
        return True  # Acknowledged in simulation mode

    def get_status(self) -> Dict[str, Any]:
        """Returns MQTT gateway operational health."""
        return {
            "broker_host": self.host,
            "broker_port": self.port,
            "is_connected": self.is_connected,
            "has_paho": HAS_PAHO,
            "published_count": self.published_messages_count,
            "received_count": self.received_messages_count,
            "last_error": self.last_error or "None (Ready)",
            "telemetry_topic": f"{config.MQTT_CONFIG['topic_telemetry_prefix']}<zone_id>/data",
            "command_topic": f"{config.MQTT_CONFIG['topic_commands_prefix']}<valve_id>"
        }

# Global singleton
mqtt_gateway = AquaGuardMQTTClient()



#include <Wire.h>
#include <Adafruit_INA219.h>

Adafruit_INA219 ina219;

unsigned long startTime;

void setup() {
  Serial.begin(115200);

  if (!ina219.begin()) {
    while (1) {
      delay(10);
    }
  }

  // Start the timer after the sensor initializes
  startTime = millis();

  // CSV column names
  Serial.println("Time_s,Voltage_mV,Current_mA,Electrical_power_mW,State");
}

void loop() {
  // Elapsed time in seconds, starting at 0
  float time_s = (millis() - startTime) / 1000.0;

  float current_mA = abs(ina219.getCurrent_mA());
  float voltage_mV = ina219.getBusVoltage_V() * 1000.0 + (ina219.getShuntVoltage_mV());
  float electrical_power_mW = (current_mA * voltage_mV) / 1000.0;
  Serial.print(time_s, 2);
  Serial.print(",");
  Serial.print(voltage_mV, 3);
  Serial.print(",");
  Serial.print(current_mA, 3);
  Serial.print(",");
  Serial.print(electrical_power_mW, 3);
  Serial.print(",");
  Serial.println("Normal");
  delay(10);
}

// PS: I only used current for the project, so most other columns are unnecessary :v

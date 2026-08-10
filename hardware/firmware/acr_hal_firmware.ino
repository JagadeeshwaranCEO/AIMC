/*
 * ACR Hardware Abstraction Layer — ESP32 Firmware
 *
 * Communicates with the ACR Python runtime over USB-Serial.
 * Commands: PING, READ, WRITE, PULSE, MUX, STATUS, CALIBRATE, CONFIGURE
 *
 * Hardware:
 *   - I2C ADC: ADS1115 (address 0x48)
 *   - I2C DAC: MCP4725 (address 0x60)
 *   - Mux control: GPIO pins for row/col selection
 */

#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <Adafruit_MCP4725.h>

// --- Pin Assignments ---
#define MUX_A0  32   // Row select bit 0
#define MUX_A1  33   // Row select bit 1
#define MUX_B0  25   // Col select bit 0
#define MUX_B1  26   // Col select bit 1
#define PULSE_EN 27  // Pulse enable (transistor gate)
#define LED_PWM  14  // LED intensity (for opto-isolator cell)

// --- I2C Addresses ---
#define ADS1115_ADDR 0x48
#define MCP4725_ADDR 0x60

// --- System State ---
Adafruit_ADS1115 ads;
Adafruit_MCP4725 dac;

float vref = 3.3;       // Reference voltage
float sense_resistor = 10000.0;  // 10k sense resistor
float pulse_voltage = 3.3;
float pulse_width_ms = 10.0;
int current_row = 0;
int current_col = 0;
unsigned long last_cmd_time = 0;

// --- Command Buffer ---
char cmd_buffer[128];
int cmd_index = 0;

void setup() {
    Serial.begin(115200);
    Wire.begin();

    // Configure GPIO
    pinMode(MUX_A0, OUTPUT);
    pinMode(MUX_A1, OUTPUT);
    pinMode(MUX_B0, OUTPUT);
    pinMode(MUX_B1, OUTPUT);
    pinMode(PULSE_EN, OUTPUT);
    pinMode(LED_PWM, OUTPUT);

    digitalWrite(MUX_A0, LOW);
    digitalWrite(MUX_A1, LOW);
    digitalWrite(MUX_B0, LOW);
    digitalWrite(MUX_B1, LOW);
    digitalWrite(PULSE_EN, LOW);
    analogWrite(LED_PWM, 0);

    // Initialize ADC
    if (!ads.begin(ADS1115_ADDR)) {
        Serial.println("-ERR ADC init failed");
        while (1) delay(100);
    }
    ads.setGain(GAIN_ONE);  // ±4.096V range

    // Initialize DAC
    dac.begin(MCP4725_ADDR);

    Serial.println("+OK ACR HAL Firmware v1.0");
}

void loop() {
    while (Serial.available()) {
        char c = Serial.read();
        if (c == '\n') {
            cmd_buffer[cmd_index] = '\0';
            process_command(cmd_buffer);
            cmd_index = 0;
        } else if (cmd_index < 127) {
            cmd_buffer[cmd_index++] = c;
        }
    }
}

void process_command(char* cmd) {
    last_cmd_time = millis();

    if (strncmp(cmd, "PING", 4) == 0) {
        Serial.println("+OK");

    } else if (strncmp(cmd, "READ ", 5) == 0) {
        int row, col;
        if (sscanf(cmd + 5, "%d,%d", &row, &col) == 2) {
            set_mux(row, col);
            float conductance = read_conductance();
            Serial.print("+OK ");
            Serial.println(conductance, 6);
        } else {
            Serial.println("-ERR READ syntax: READ row,col");
        }

    } else if (strncmp(cmd, "WRITE ", 6) == 0) {
        int row, col;
        float target;
        if (sscanf(cmd + 6, "%d,%d,%f", &row, &col, &target) == 3) {
            set_mux(row, col);
            float result = program_cell(target);
            Serial.print("+OK ");
            Serial.println(result, 6);
        } else {
            Serial.println("-ERR WRITE syntax: WRITE row,col,target");
        }

    } else if (strncmp(cmd, "PULSE ", 6) == 0) {
        int row, col, direction;
        float strength;
        if (sscanf(cmd + 6, "%d,%d,%d,%f", &row, &col, &direction, &strength) == 4) {
            set_mux(row, col);
            float before = read_conductance();
            apply_pulse(direction, strength);
            delay(10);
            float after = read_conductance();
            float delta = after - before;
            Serial.print("+OK ");
            Serial.println(delta, 6);
        } else {
            Serial.println("-ERR PULSE syntax: PULSE row,col,dir,strength");
        }

    } else if (strncmp(cmd, "MUX ", 4) == 0) {
        int row, col;
        if (sscanf(cmd + 4, "%d,%d", &row, &col) == 2) {
            set_mux(row, col);
            Serial.println("+OK");
        } else {
            Serial.println("-ERR MUX syntax: MUX row,col");
        }

    } else if (strncmp(cmd, "STATUS", 6) == 0) {
        float v = read_adc_voltage();
        float temp = temperatureRead();
        Serial.print("+OK ");
        Serial.print(v, 4);
        Serial.print(",");
        Serial.println(temp, 1);

    } else if (strncmp(cmd, "CONFIGURE ", 10) == 0) {
        char param[32];
        float value;
        if (sscanf(cmd + 10, "%s %f", param, &value) == 2) {
            if (strcmp(param, "pulse_voltage") == 0) pulse_voltage = value;
            else if (strcmp(param, "pulse_width") == 0) pulse_width_ms = value;
            else { Serial.println("-ERR unknown parameter"); return; }
            Serial.println("+OK");
        } else {
            Serial.println("-ERR CONFIGURE syntax: CONFIGURE param value");
        }

    } else {
        Serial.println("-ERR unknown command");
    }
}

void set_mux(int row, int col) {
    digitalWrite(MUX_A0, row & 1);
    digitalWrite(MUX_A1, (row >> 1) & 1);
    digitalWrite(MUX_B0, col & 1);
    digitalWrite(MUX_B1, (col >> 1) & 1);
    current_row = row;
    current_col = col;
    delay(5);  // Settling time
}

float read_adc_voltage() {
    int16_t raw = ads.readADC_Differential_0_1();
    float voltage = raw * 0.125 / 1000.0;  // 0.125mV per LSB at GAIN_ONE
    return voltage;
}

float read_conductance() {
    float voltage = read_adc_voltage();
    if (voltage <= 0) return 0.0;
    float current = voltage / sense_resistor;
    float conductance = current / vref;
    return conductance;
}

float program_cell(float target_conductance) {
    // Simple iterative programming
    float current = read_conductance();
    int max_steps = 50;
    int step = 0;

    while (abs(current - target_conductance) > 0.001 && step < max_steps) {
        int direction = (target_conductance > current) ? 0 : 1;  // 0=SET, 1=RESET
        apply_pulse(direction, 1.0);
        delay(5);
        current = read_conductance();
        step++;
    }
    return current;
}

void apply_pulse(int direction, float strength) {
    float dac_voltage = pulse_voltage * strength;
    uint16_t dac_value = (uint16_t)(dac_voltage / 3.3 * 4095);

    if (direction == 0) {
        // SET pulse: positive voltage
        dac.begin(MCP4725_ADDR);
        dac.setVoltage(dac_value, false);
        digitalWrite(PULSE_EN, HIGH);
        delay((int)(pulse_width_ms * strength));
        digitalWrite(PULSE_EN, LOW);
        dac.setVoltage(0, false);
    } else {
        // RESET pulse: negative voltage (use polarity switch)
        dac.setVoltage(dac_value, false);
        digitalWrite(PULSE_EN, HIGH);
        delay((int)(pulse_width_ms * strength));
        digitalWrite(PULSE_EN, LOW);
        dac.setVoltage(0, false);
    }
}

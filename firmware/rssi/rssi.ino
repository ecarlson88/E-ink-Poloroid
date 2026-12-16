/* Wi-Fi signal strength test for the antenna placement (Task 7).
 *
 * Board: XIAO_ESP32S3 (Arduino-ESP32 4.0.0 or later), with its antenna plugged into the U.FL;
 * or the ESP32-S3 Super Mini ("ESP32S3 Dev Module", USB CDC On Boot enabled), whose antenna is
 * on the board, so only the board's position can be tested.
 * Copy secrets.example.h to secrets.h and fill in your Wi-Fi. Open the Serial Monitor at
 * 115200 baud. Once a second it prints the signal strength (RSSI, in dBm: closer to 0 is
 * better), the average of the last 10 readings, and the worst and best since the last reset.
 *
 * For each antenna position (flat on the fridge, then on 1, 2, 3 mm of foam), place it,
 * type r and Enter to start a new run, wait 20 s or so, and note the average.
 * Rough guide: -70 dBm or better is comfortable; below about -80 dBm is unreliable.
 * Move your hand and body away while it reads: they change the numbers too. */
#include <WiFi.h>

#include "secrets.h"

static const int WINDOW = 10;
static int recent[WINDOW];
static int count = 0, run = 1, worst = 0, best = -200;

static void reset_run(void)
{
    count = 0;
    worst = 0;
    best = -200;
    Serial.printf("\n--- run %d ---\n", run++);
}

static void connect(void)
{
    Serial.printf("Joining %s", WIFI_SSID);
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print('.');
    }
    Serial.printf("\nJoined: channel %ld, access point %s\n", (long)WiFi.channel(), WiFi.BSSIDstr().c_str());
    reset_run();
}

void setup()
{
    Serial.begin(115200);
    delay(1500);   /* time to open the Serial Monitor */
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);
    connect();
}

void loop()
{
    while (Serial.available()) {
        if (tolower(Serial.read()) == 'r') reset_run();
    }
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Lost the connection (a very weak signal does this)");
        connect();
    }
    int rssi = WiFi.RSSI();
    recent[count % WINDOW] = rssi;
    count++;
    if (rssi < worst) worst = rssi;
    if (rssi > best) best = rssi;
    int n = count < WINDOW ? count : WINDOW;
    long sum = 0;
    for (int i = 0; i < n; i++) sum += recent[i];
    Serial.printf("RSSI %4d dBm   average of last %2d: %4ld   worst %4d   best %4d\n", rssi, n, sum / n, worst, best);
    delay(1000);
}

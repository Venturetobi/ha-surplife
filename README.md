# SurpLife LAN

A custom Home Assistant integration for compatible SurpLife LAN aquarium-light controllers.

> **Compatibility:** The protocol implementation is currently based on the SurpLife ZG-BK38 controller. Other models have not yet been verified.

## Features
- Local TCP connection (default port `5577`)
- Power switch and live light-status sensor
- Red, green, blue and white channel controls (0–255)
- No cloud account or external service required

## Installation with HACS
1. Open HACS and select **Integrations**.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/Venturetobi/ha-surplife` as an **Integration**.
4. Find **SurpLife LAN** and download it.
5. Restart Home Assistant.
6. Add **SurpLife LAN** under **Settings → Devices & services → Add integration**.
7. Enter the controller IP address and TCP port (default `5577`).

## Manual installation
Copy `custom_components/surplife` into the `custom_components` directory of your Home Assistant configuration.

## Entities
- Switch: light power
- Binary sensor: live light status
- Number entities: red, green, blue and white channels (0–255)

## Support
Please open an issue on GitHub and include your controller model and Home Assistant version. Remove private information from logs before posting.

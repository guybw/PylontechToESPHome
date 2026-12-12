# PylontechToESPHome setup guide

This guide takes a ready-made Pylontech bridge to a working battery monitor in Home Assistant, in about 20 minutes. Your board already has ESPHome on it, with no WiFi details and no Pylontech configuration yet. You join it to your WiFi from your phone, adopt it into ESPHome, then install the Pylontech configuration wirelessly. You never need to plug it into a computer.

## What you need before you start

- **The bridge**: an ESP32 (D1 Mini ESP32) on the RS232/RS485 hat, in its case.
- **A USB power supply and cable**: any phone charger works.
- **A phone, tablet or laptop with WiFi**, to give the board your WiFi details.
- **ESPHome 2026.3.0 or newer.** The *ESPHome Device Builder* add-on in Home Assistant is fine. Check the version under **Settings → Add-ons → ESPHome Device Builder**.
- **Home Assistant 2026.9 or newer**, for the Pylontech integration at the end.
- **Your WiFi name and password.** The ESP32 only uses 2.4 GHz WiFi, so it cannot join a network that is 5 GHz only.
- **A battery lead**, needed only at the end: a normal straight-through Ethernet patch lead for RJ45 batteries (US2000C, US3000C, US5000 and newer), or a 1-to-1 wired RJ11 lead for the US2000B.

## Powering up the board

Plug the board into a USB power supply. Leave the battery unplugged for now. Put the board within reach of your WiFi router for setup; you can move it to the battery afterwards.

1. Plug the USB cable into the board, then into the power supply.
2. Check that a light on the board comes on. That shows it has power. The yellow status light stays off for now, because the blank firmware does not use it.
3. Wait about a minute. With no WiFi details saved, the board starts its own WiFi hotspot.

If the board already knows a WiFi network that is in range, it joins that instead and no hotspot appears.

## Getting the board onto your WiFi

You join the board's hotspot from your phone, and a setup page opens where you pick your WiFi. It works like signing in to hotel WiFi.

1. On your phone, open the WiFi settings and look for a new network named after the board, such as `esphome-web-a1b2c3`. Connect to it.
2. The setup page should open by itself within a few seconds. If it doesn't, open a web browser and go to `http://192.168.4.1`.
3. The page lists the WiFi networks the board can see. Tap yours, or type its name.
4. Enter your WiFi password and tap **Save**.
5. The board saves the details, closes its hotspot and joins your WiFi. Your phone drops off the hotspot and goes back to your normal WiFi by itself.
6. If your phone warns that the hotspot has no internet, choose to stay connected. That is expected during setup.

The board now remembers your WiFi and rejoins it every time it powers up. If you typed the password wrong, the hotspot comes back after about a minute so you can try again.

**Check it worked:** the board should appear in your router's list of connected devices within a minute or two. Note its IP address there; you need it in the install step.

## Adding the device in ESPHome

Once the board is on your WiFi, ESPHome finds it by itself. You then adopt it, which makes ESPHome create a configuration file for it.

1. In Home Assistant, open **Settings → Add-ons → ESPHome Device Builder → Open Web UI**.
2. Within a minute a card appears with a **Discovered** label and a name like `esphome-web-a1b2c3`. Click **Adopt** on it.
3. In the adopt dialog, leave the name as it is for now and click **Adopt**. If ESPHome asks for your WiFi details, enter the same network name and password you used in the last section.
4. ESPHome creates a config file and offers to install it. **Close that dialog without installing**. You will replace the contents first.
5. The device now has its own card in ESPHome, with **Edit**, **Install** and **Logs** buttons.

**Home Assistant may also announce the device.** A notification under **Settings → Devices & services** may say *ESPHome discovered*. **Leave it alone for now: don't click Configure, and don't click Ignore, because an ignored device is hidden later**. You will add it properly at the end, once it has its encryption key.

## Secrets: WiFi details and API encryption key

Your WiFi password, the API encryption key and the update password go in ESPHome's **secrets** file, not in the device's own config. The Pylontech config then refers to them by name with `!secret`, so you can share or copy the config without giving away passwords.

### 1. Copy the API encryption key

The API encryption key is the password Home Assistant uses to talk to the board. ESPHome made one for you when you adopted it.

1. On the device's card in ESPHome, click **Edit**.
2. Find these lines near the middle of the file:

```yaml
api:
  encryption:
    key: "k3Yq8...a long string ending in ="
```

3. Copy the key: everything between the quote marks, without the quotes. It is 44 characters long and usually ends in `=`.
4. Paste it somewhere safe for a minute, such as a text editor. You need it twice: in the secrets file now, and in Home Assistant at the end.
5. Close the editor without changing anything.

### 2. Add your entries to the secrets file

1. In ESPHome, click **Secrets** in the top-right corner (on narrow screens it is under the **⋮** menu).
2. The file may already hold `wifi_ssid` and `wifi_password` lines. If it does, check they are right and keep them. If not, add them.
3. Add the lines below, using your own values. The names on the left must be exactly as shown, because the Pylontech config looks for them by name.

```yaml
wifi_ssid: "YourWiFiName"
wifi_password: "YourWiFiPassword"
pylontech_api_key: "paste-the-44-character-key-here="
pylontech_ota_password: "PickSomethingLong"
```

4. Click **Save**, then close the secrets editor.

Rules that catch people out:

- Keep the quote marks around every value, especially passwords containing `#`, `:` or spaces.
- WiFi names and passwords are case-sensitive. `MyWiFi` and `mywifi` are different networks.
- Each name appears only once in the file. If `wifi_ssid` is already there, edit that line rather than adding a second one.
- `pylontech_ota_password` is a new password you make up. It protects wireless updates to the board, so keep a note of it with the API key.

## Installing the PylontechToESPHome configuration

You replace the adopted config with the project's ESP32 example, set the network address, and install it. Use the **ESP32** example only. The ESP8266 file uses different pins and the board will hear nothing from the battery.

### 1. Replace the config

1. Open the ESP32 example in your browser: [pylontech\_example\_esp32.yaml](https://raw.githubusercontent.com/guybw/PylontechToESPHome/main/pylontech_example_esp32.yaml). Select all of it and copy it.
2. In ESPHome, click **Edit** on the device's card.
3. Select everything in the editor (Ctrl+A, or Cmd+A on a Mac) and delete it.
4. Paste the example in.
5. Check the `api:` section reads exactly like this. It points at the key you saved in the secrets file:

```yaml
api:
  encryption:
    key: !secret pylontech_api_key
```

### 2. Set the network address

Home Assistant finds the board by its IP address, so the board needs one that never changes. Pick one of these two options.

**Option A: a fixed address in the config.** Edit the `manual_ip:` block to suit your network:

```yaml
  manual_ip:
    static_ip: 192.168.1.50     # a free address outside your router's DHCP range
    gateway: 192.168.1.1        # your router's address
    subnet: 255.255.255.0
```

Your router's address is printed on its label or shown in its app. If your router is `192.168.0.1`, the board's address must also start `192.168.0.`. Choose an address no other device uses.

**Option B: let the router choose (easier).** Delete the four `manual_ip:` lines completely. After installing, find the board in your router's list of devices and reserve its address there (often called *DHCP reservation* or *always use this IP*).

### 3. Check the rest

- `name: pylontech` sets the name shown in ESPHome and Home Assistant. Leave it unless you have two stacks; then give each its own name, using only lowercase letters, numbers and hyphens.
- Leave the `uart:` and `serial_proxy:` sections as they are. The pins match the hat, and `name: "Pylontech Console"` must stay exactly as written.
- Click **Save**.

### 4. Install it wirelessly

The new config gives the board a new name, and with Option A a new address. A wireless install goes to that new name or address, which the board doesn't have yet. So for this first install only, tell ESPHome where the board is now: add a `use_address:` line under `wifi:`, using the IP address you noted from your router.

```yaml
wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  use_address: 192.168.1.123   # the board's CURRENT address, from your router
```

1. Add the `use_address:` line with the board's current IP, lined up with `ssid:` and `password:`. Click **Save**.
2. Click **Install** at the top right of the editor, then **Wirelessly**.
3. ESPHome compiles the firmware, which takes 3 to 10 minutes the first time, then sends it to the board. Keep the board powered until it finishes.
4. The board restarts, and the log shows it joining your WiFi. Look for `WiFi Connected` and its IP address. With Option A, that is now the address you set.

**Then remove the temporary line.** `use_address:` points at the board's old address, so later installs would go to the wrong place if you leave it in.

1. Click **Edit**, delete the `use_address:` line, and click **Save**.
2. Click **Install → Wirelessly** once more. This checks that ESPHome finds the board under its new name and address, and should finish in a minute or two.

**From now on**, click **Install → Wirelessly** whenever you change the config. You can now move the board and its USB supply next to the battery.

## Wiring to the battery and adding to Home Assistant

Plug the board into the master battery's **Console** port, add it to the ESPHome integration with your API key, then add the Pylontech integration.

### 1. Connect the battery

1. Find the port labelled **Console** on the battery. Don't use the RS485 or CAN ports.
2. On a stack of several modules, use the **master** module. That is usually the one your inverter's cable plugs into. If you only see one module's data later, you are on the wrong one (see Troubleshooting).
3. Connect the lead:
   - **US2000C, US3000C, US5000 and newer (RJ45)**: a normal Ethernet patch lead from the battery's Console port to the board's RJ45 socket.
   - **US2000B (RJ11)**: an RJ11 lead wired 1-to-1, into the board's RJ11 socket. An ordinary phone cord is wired crossed over and will not work.
4. Power the board from any USB supply.

### 2. Add the board to Home Assistant

1. Go to **Settings → Devices & services**. Under **Discovered**, the ESPHome device `pylontech` should appear. Click **Add** (or **Configure**).
2. When asked for the encryption key, paste the 44-character API key you saved earlier.
3. Pick an area if you like, then click **Finish**.

If it doesn't appear, click **Add integration → ESPHome**, enter the board's IP address and port `6053`, then the key.

### 3. Install and add the Pylontech integration

1. Go to **Settings → Marketplace**, search for **Pylontech (ESPHome bridge)**, install it, and restart Home Assistant. If it isn't listed, use **Add from link** with `https://github.com/guybw/PylontechToESPHome`.
2. Go to **Settings → Devices & services → Add integration** and choose **Pylontech (ESPHome serial bridge)**.
3. Pick **pylontech: … (Pylontech Console)** from the serial port list, paste the API key again, and click **Submit**.

Within a minute a **Pylontech** device appears, with about 15 sensors (state of charge, voltage, power, cell health) and one **Battery** device per module. Options, the battery card and the services are covered in the [project README](https://github.com/guybw/PylontechToESPHome).

## Troubleshooting

Most problems come from the cable, the WiFi band, or a key that doesn't match exactly.

| Problem | What to do |
| --- | --- |
| No hotspot appears | Wait two minutes after powering up. If the board was set up before and that WiFi is in range, it joins it instead; check your router's device list. Try a different USB power supply, as some can't supply enough current. |
| The setup page doesn't open | Stay connected to the hotspot and go to `http://192.168.4.1` in a browser. Turn off mobile data for a moment if the phone keeps leaving the hotspot. |
| WiFi setup fails or the hotspot keeps coming back | Check the network is 2.4 GHz and the password is right (case matters). Move the board nearer the router. Some mesh systems need 2.4 GHz turned on separately. |
| The board never shows as Discovered in ESPHome | Home Assistant and the board must be on the same network (not a guest or IoT network that blocks discovery). Give it two minutes, refresh the page, and check the board appears in your router's device list. |
| Wireless install says it can't find or connect to the board | Check `use_address:` holds the board's current IP from your router, then try again. |
| Install worked but the board can't be reached afterwards | With a fixed address, the address is in use or doesn't match your network. Find the board in your router's list, put its current address in `use_address:`, fix `manual_ip:` or switch to Option B, and install again. |
| Compile error mentioning `serial_proxy` | ESPHome is older than 2026.3.0. Update the ESPHome Device Builder add-on and try again. |
| Compile error mentioning `secret` | A name in the config has no matching line in the secrets file. Check spelling: `wifi_ssid`, `wifi_password`, `pylontech_api_key`, `pylontech_ota_password`. |
| Home Assistant says *Failed to connect* or *invalid key* | The key in Home Assistant must match `pylontech_api_key` exactly. Copy it again from the secrets file, with no spaces or quote marks. |
| The Pylontech device appears but every sensor is *Unavailable* | The board is fine but can't hear the battery. Check the lead is in the **Console** port, the RJ45 lead is straight-through, or the RJ11 lead is wired 1-to-1. |
| Only one module shows, and no stack totals | You are plugged into a slave module. Move the lead to the master module's Console port. |
| Battery was fully powered off and now says nothing | The integration sends a wake-up signal by itself after a few failed polls. You can also run the `pylontech_esphome.wake` action from **Developer tools → Actions**. |

Still stuck? Open the board's **Logs** in ESPHome and copy the last 30 lines when you get in touch.

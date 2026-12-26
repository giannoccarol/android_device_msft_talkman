# Lumia 950 (talkman), LineageOS 24.0 (Android 17)

Work in progress. It has run on one phone, an RM-1104 (single SIM), since 2026-12-23: see
[First boots](#first-boots-2026-12-23) for what works and what has not been tried. The bootloader, the TWRP and the
installer for the Lumia 950 are ready too (see below).

`lineage-24-talkman` starts from `lineage-24-cityman`, the Lumia 950 XL tree (`README-cityman.md` describes what
it carries: the Android 16 and 17 port, camera, iris, radio, audio). The two phones share most of the hardware,
the kernel (`Image.gz-dtb` has both DTBs) and the blobs. What changes on the Lumia 950:

| | Lumia 950 XL (cityman) | Lumia 950 (talkman) |
|---|---|---|
| SoC | MSM8994, 4 A53 + 4 A57, Adreno 430 | MSM8992, 4 A53 + 2 A57, Adreno 418 |
| `soc_id` | 207 | 251 |
| Firmware signature | HW_ID `009400E1` | HW_ID `009690E1` |
| Panel | Sergej, 5.7" | Duke, 5.2" (both 1440x2560) |
| Battery | 3340 mAh | 3000 mAh (BV-T5E) |
| Wi-Fi PCIe | RC1 | RC0 |
| Dual SIM model | RM-1116 | RM-1118 |

## Bootloader, TWRP and installer

Used on one phone so far, an RM-1104 (single SIM), on 2026-12-23:

- LK: [`talkman` branch of lk2nd-cityman](https://github.com/giannoccarol/lk2nd-cityman/tree/talkman), lk2nd with a
  driver for the Duke panel. The menu shows up on screen, fastboot works, and it starts Android and TWRP. On a normal
  boot it leaves the logo of the UEFI on the screen until the boot animation.
- TWRP for Android 17: [release](https://github.com/giannoccarol/android_device_msft_talkman/releases/tag/twrp-talkman-a17-20261223),
  with the kernel of this port. Screen, touch, adb and internal storage work.
- Installer: [`talkman` branch of the installer](https://github.com/giannoccarol/installer-cityman-a16/tree/talkman),
  `-Device talkman`. It goes from Windows 10 Mobile to the ROM. On this phone the ROM went in by hand the first time
  and with the installer (Update mode) after that.

## Done in this branch

- Identity: `lineage_talkman`, `androidboot.hardware=talkman`, `init.talkman.*`, `fstab.talkman`,
  `sensors.talkman`, `lights.talkman`, `thermal.talkman`, `device/msft/talkman`, `vendor/msft/talkman`. Internal
  names (camera macros, SELinux types, radio and thermal service binaries, `CitymanParts`, `cityman-iris`) stay
  as they are, so changes from `lineage-24-cityman` still merge.
- Six CPUs: power script, cpusets, irqbalance, core_ctl (A57 range 1-2), input boost at 1.248 GHz, A57 up to
  1.824 GHz.
- thermal-engine and the AIDL thermal HAL on the MSM8992 tsens ids (cpu0-1 7, cpu2 9, cpu3 10, cpu4 13, cpu5 14).
- Power profile with the keys Android 17 reads (`cpu.core_speeds/core_power`, `cpu.suspend/idle`,
  `screen.*.display0`, `audio`, `video`; the old `cpu.speeds/cpu.active` keys counted the CPU as zero): bullhead
  MSM8992 values, Nexus 6P display values, 3000 mAh. Nothing measured on the phone. When merging
  `lineage-24-cityman`, keep this file: the cityman one is 4+4 MSM8994.
- Install safety: the zip stops when `/sys/devices/soc0/soc_id` is not 251 (the Lumia TWRPs run on both phones and
  report the same names); no LK or TWRP in the zip (`bootchain/` holds the Lumia 950 XL ones). The Updater reads
  `a17.json` in the `ota` branch of this repository, written with `tools/updater-json.py` at every release.
- Vendor (`lineage-24-talkman` of the vendor tree): ADSP and Venus firmware signed for the MSM8992; no MSM8994 MBA
  or modem, so the modem comes from the phone's modem partition.
- Kernel DT (`lineage-24-cityman` of the kernel, `280ea769e3d`). Checked in TWRP: the kernel takes over the display
  that the official LK leaves on (the screen stayed black before), panel off command, full brightness range, kernel
  thermal limits on the six cores, original battery. Not tried yet: microSD card detect and 1.8 V, 47 kOhm
  replacement battery, automatic switch-off of the iris camera IR LED.
- Cameras in the kernel DT (`d7a949da4c1`): the 950 uses `camera-cityman.dtsi`, the file of the Lumia 950 XL, because
  modules, rails, GPIOs and CCI addresses are the same. Seen in TWRP: rear IMX230, front and iris sensors answer with
  their ids, and so do the lens controller and the flash; the torch lights.
- Cameras in Android: the vendor tree has the Nexus 5X files (VFE 4.4), the Nexus 6P ones gave green pictures. The
  modules are turned by 180 degrees from the 950 XL: rear 90, front 270 (`sensor_lib_imx230.c`, `sensor_lib_vs6955.c`;
  the sensor library wins over the angle in the kernel DT).
- Boot animation: `init.talkman.rc` starts the power HAL together with SurfaceFlinger, which asks it for a boost with its
  first frames and waits. Before that the screen stayed black for 50 seconds. The 950 XL tree has the same wait.
- Always-on display (`119e7e2e98c`): the Duke panel gets the idle mode commands of the 950 XL panel. In TWRP it goes to
  doze and back without DSI errors; how it looks and what it saves is still to be seen in Android.
- USB-C (`e43bb527037`, `adbdfe6b8bd`): UC120, mux and ANX7816 are wired as on the Lumia 950 XL and use the same nodes,
  except the function of two SPI pins, which the Wi-Fi no longer claims, and the thresholds (nominal here). In TWRP the
  UC120 passes its self test and reads the cable orientation and the current of a PC port, and the ANX7816 answers with
  its id. No adapter, dock or USB device tried yet.
- Protected video: `drm` has protobuf as it was in Android 8.1, which the Widevine library of the vendor tree was
  linked with, and the script which builds it. Without it, and without a `libcrypto_shim` for the vendor, the library
  never loaded. L3 only, in software.
- Wi-Fi settings: `overlays/TalkmanWifiOverlay` turns on the 5 GHz hotspot (802.11ac, on channels that can start) and
  the search for saved networks with the screen off. They were in an overlay that nothing reads since the Wi-Fi became a
  module, in Android 12.
- Clock: `timekeep` comes from a [fork](https://github.com/giannoccarol/android_hardware_sony_timekeep/tree/lineage-24-cityman)
  of the LineageOS one, which lost up to one second at every boot without a network.
- Radio without a SIM: the helper in the kernel tree (`5d2ed3387c9`) turns the radio line on also without a SIM or before
  its PIN, so that the phone looks for a network, which emergency calls need. Without a SIM it finds a cell, but no such
  call has been made: do not count on it.
- These last four are new in the build of 2026-12-25. On the phone the 5 GHz hotspot starts (no client connected yet) and
  the Widevine service loads its libraries (no protected video played yet).
- Newer than that build: the sound trigger library is gone, because it failed to load and sooner or later took the audio
  service down with it, and the radio answers the requests that its 1.1 service does not know. Without an answer the phone
  stayed awake for 65 seconds each time instead of one.
- Checked in TWRP with this kernel: ADSP (sound card), Venus, the modem from the phone's own partition, Wi-Fi on RC0
  with the Lumia 950 board data (networks on both bands), the I2C addresses the sensors HAL uses (IMU, magnetometer,
  barometer, proximity and light), the tsens ids of cpu2 to cpu5 by loading one core at a time.
- The install checks of `releasetools.py`, tried with a zip that writes nothing: it goes through on the 950 and stops
  when the SoC is another one.

## First boots, 2026-12-23

Seen in Android on the RM-1104 (SELinux permissive): display, touch, brightness, GPU, all six cores, sound card, Wi-Fi,
rear and front camera, video recording, torch, camera button, charging from a PC, a wall charger and Qi, double tap to
wake, always-on display. The nine hardware sensors are listed; proximity, light and screen rotation work. Bluetooth and NFC turn on, nothing has been paired or read yet.

With a SIM (Iliad): LTE, mobile data, sending SMS, outgoing calls over 3G with earpiece and microphone.

Found and fixed on the way, in the shared kernel unless noted:

- The first boot of the day ended in a kernel crash 0.54 s after the start, when `msm_thermal` powered up the A57 cluster
  only to read its frequencies. The kernel does not do that any more (`08597b42a1c`), and it has not come back.
- The SIM was never read: the helpers for the Windows modem firmware only knew the 950 XL (`b246572a05a`).
- The modem crashed when LTE and Wi-Fi were on together: `qcom,wlan-no-modem-coex`, as on the 950 XL (`6926cf5d8d0`).
- The phone whistled at about 4 kHz while the camera was closed: the supply of the focus coil was always on
  (`fab2ac69556`, same change as `ee7c7cc1db4` on the 950 XL).
- A PC port charged at 300 mA until the next replug (`c170a3cab7d`).
- Every restart of adbd could corrupt memory and restart the phone, on the 950 XL too (`7e57e61ae58`).
- LK switched the logo off at every boot (LK `bbbe30bb`).

The [installer](https://github.com/giannoccarol/installer-cityman-a16/tree/talkman) has installed the ROM on this phone in
Update mode, data kept, from Linux with PowerShell 7.

Not tried yet: incoming calls and SMS, the loudspeaker in a call, Bluetooth audio, GPS, headphones, microSD, USB-C
adapters, OTG, iris unlock, RM-1118 (dual SIM). VoLTE does not work on Iliad: the network
answers 503 and the call goes to 3G.

## To do

- Audio: the TAS2553 speaker amplifier is in `common/audio.dtsi` and its Quaternary MI2S DAI in `msm8992.dtsi`. Mixer
  paths, `audio_platform_info.xml` and the ACDB files are the cityman ones. The original firmware has one calibration
  set for both phones (`*_cal_8994.acdb`), indexed by app types the HAL does not ask for: it has to be converted, then
  tried on the phone.
- perfd: the vendor ships the perfd of the OnePlus 2, which knows the MSM8992 too (it has a case for `soc_id` 251);
  check on the phone that it handles two A57s, else go back to the one of bullhead.
- Camera: the tuning, which is the one of the 950 XL, and the orientation of the iris camera (90, as on the 950 XL).
- Display: brightness curve (now the Sergej panel table), density 564 is right for 5.2".
- Measure thermal steps, pop_mem and GPU sensor ids. `msm_therm`, used by the skin rules, reads right on the phone;
  `quiet_therm` and `pa_therm1` are not fitted and read -40 C, so no rule may use them.
- The `bootchain/` step (LK and TWRP in the zip).

## Credits

This branch builds on the work of others. Lumia 950 sources used here:

- **Android4Lumia950** (djokcho, EpicLPer, sonic011gamer, j0sh1x and the community): the talkman device tree
  (`Android4Lumia950/android_device_msft_talkman`, `lineage-18.1-talkman` @ `085f931`) that the cityman tree, and so
  this one, was forked from; the talkman vendor tree (`Android4Lumia950/android_vendor_msft_talkman`,
  `lineage-18.1-julian` @ `4bc7a01`); the commonized `android_kernel_mmo_msm8994` with the talkman DT.
- **sonic011gamer** (Android4Lumia950): the first talkman port on the Nexus 5X (bullhead) base, with the rename of
  the trees to talkman (`d2ede8f`), the talkman bring-up (`df8c18b`), AOD (`87836a7`) and the software gatekeeper
  (`5fb07a8`) in the device tree; the Lumia 950 blobs in the vendor tree (`637382e`), source of the MSM8992 ADSP
  and Venus firmware this branch ships; the MMO devicetree for talkman and cityman in the kernel (`4042ac3f974`);
  the Lumia 950 TWRP image of the official installer (`774019c8`), which the TWRP for Android 17 is made from, and
  its partition and provisioning scripts.
- **EpicLPer** (Android4Lumia950): the AP I2C sensors HAL and the PN547 NFC configuration (`5f7c122`, `58be84b`),
  the magnetometer and gyroscope calibration (`09c43fd`), the GNSS NMEA fix (`74ddc9f`) and the mmo kernel build
  (`5ae46ed`) of the talkman device tree; the AP sensor I2C buses of the talkman DT (`7d96420fc1e`).
- **djokcho** (Android4Lumia950): maintainer of the talkman trees (merges `0caaaf0`, `085f931`, vendor `4bc7a01`);
  in the kernel the flashlight on both phones (`026ad243e88`) and the USB and charging fixes of the shared DT
  (`73fe86913b4`); the Android4Lumia950 lk2nd fork (`80dcd678`) with the device tree of the Lumia 950 panel
  (`ec99a925`), which the LK starts from; the official installer and the device tree of its Lumia 950 TWRP.
- **hiru**, **razorloves** and the LineageOS bullhead maintainers (Kevin F. Haggerty for the bullhead vendor
  import `8329d64`): the bullhead LineageOS 18.1 tree the talkman tree started from.
- **Google/LGE** (bullhead, Nexus 5X, MSM8992): the camera stack in the vendor tree, the power script and the A57 frequency policy, the cpusets of the
  talkman tree, and the power profile values for CPU, audio DSP, video, modem, GPS, Wi-Fi, camera and flash
  (`device/lge/bullhead`, as kept in the talkman tree).
- **The Android Open Source Project** (Google, Nexus 6P): the display values of the power profile
  (`device/huawei/angler`, read from `LineageOS/android_device_huawei_angler` `lineage-17.1`), as on the cityman.
- **Google**: protobuf, in `drm` as it is in [AOSP](https://android.googlesource.com/platform/external/protobuf) at
  `android-8.1.0_r1` ([licence](drm/LICENSE.protobuf)).
- **Sony Mobile** (Per Astrand, Alin Jerpelea and contributors) and LineageOS: `timekeep`, which keeps the time over a
  reboot.
- **Qualcomm / Code Aurora Forum**: `msm8992.dtsi` (CPU frequency tables, tsens ids, `msm_thermal` sensors, GPU
  levels) and the MSM8992 `soc_id` in socinfo (Stepan Moskovchenko, `60a841a89af`), used for the thermal-engine
  rules, the thermal HAL and the install check.
- **Himanshu Raj** (hraj9258): the angle of the rear camera of the 950 (90, in his talkman camera DT); the Hill flash
  over CCI (`a44648b956e`) and the pstore placement (`4dadc1ce859`) in the shared kernel; the microSD card detect polarity and the LDO13 range (`ee9f9dbea62`) and the ID of the 47 kOhm
  replacement battery (`56808d5d492`), measured on a Lumia 950 and used in its DT; talkman camera work (gitlab.com/hraj9258/android_device_msft_talkman `lineage-18.1-talkman`
  @ `901b039`, github.com/hraj9258/android_kernel_mmo_msm8994 `talkman-cam-clean`), credited in
  `README-cityman.md` for the cityman camera; his `msm8992-talkman-camera.dtsi` showed that the 950 wires its cameras
  like the 950 XL.
- **archienz**: the Lumia 950 Wi-Fi board data (`archienz/android_device_msft_talkman` @ `1d143f5`, the same file as in
  `Android4Lumia950/firmware-microsoft-talkman`) and the CSI lane order of the rear camera, measured on a Lumia 950.
- **WOA-Project**: the ACPI tables of both phones (`WOA-Project/Lumia950XLPkg`, `AcpiTables/8992` and `8994`), used to
  check what the 950 shares with the 950 XL and for the USB-C pins. The UC120 driver of the shared kernel builds on
  `WOA-Project/Ice5Lp2k` (Bingxing Wang, Gustave Monce) and `WOA-Project/LumiaUSBC` (Googulator); full list in
  `Documentation/arm64/cityman-credits.txt` of the kernel.

Inherited from the Lumia 950 XL tree, with details in `README-cityman.md` (Credits): shadowofleaf96 (audio),
archienz (camera measurements on the Lumia 950), lk2nd (Stephan Gerhold and contributors), the OnePlus 2 ports
(LineageOS, mukul2259, _undead, davigamer987/dvg987), LineageOS and TheMuppets, LineageOS-UL, ximi-libra-test,
the Android4Lumia950 `lineage-21.0` kernel (j0sh1x, Yaroslav Zviezda/acroreiser, Derek, mukul2259),
WOA-Project/SynapticsTouch (Bingxing Wang and the LumiaWoA authors), Pierre-Hugues Husson (phhusson), krazey,
amikhasenko and ewan-xu (VoLTE), Samsung and Park Ju Hyung (arter97, exFAT), Huawei/Google (angler).

Consulted for the Lumia 950, not used in this branch so far: archienz's radio and MBA notes
(`lineage-18.1-talkman-hw` @ `e33ff2c`), Mainline4Lumia (Sebastiano Barezzi, talkman on Linux 5.15),
WOA-Project/Specifics-Talkman (Windows drivers).

# Update list for the LineageOS Updater (talkman)

The Updater app of the Lumia 950 ROM reads `a17.json` (`lineage.updater.uri` in `product.prop` of the device
branch). It is written by `tools/updater-json.py` from the zip attached to each release, in the API v2 format. The
Updater offers a build that is newer than the one running.

- `a17.json`: Android 17 builds (`lineage-24-talkman`).

This branch holds only these files. The Lumia 950 XL has its own lists in `android_device_msft_cityman`: never mix
them, the two ROMs are different.

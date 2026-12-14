# Uploading Plead the Fib to Steam (SteamPipe)

| | |
|---|---|
| App | Plead the Fib, AppID **5878610** |
| Depot | Windows, **5878611** (confirm in Steamworks > SteamPipe > Depots) |
| Content | the Windows export folder `Desktop\courtroomsim\exe\` |

Files here:

- `app_build_5878610.vdf`: the app build (content folder, output folder, which depots). `SetLive` is empty: builds never go live by themselves.
- `depot_build_5878611.vdf`: what goes into the Windows depot. Everything in the export folder except `*.pdb`, `steam_appid.txt` and `server.cfg`.
- `rich_presence_english.vdf`: friends-list text, uploaded separately (Edit Steamworks Settings > Community > Rich Presence).
- `output/`: logs and build cache that steamcmd writes. Git-ignored, never commit it.

**Never** write your Steam username, password or any keys into these files or the repo. steamcmd asks for them when it runs.

---

## One-time setup

### 1. Get steamcmd (Steamworks SDK)

1. Go to **partner.steamgames.com**, log in, and click **Download the Steamworks SDK** (top-right, or partner.steamgames.com/downloads).
2. Unzip it **outside the repo**, for example to `C:\steamworks_sdk\`.
3. steamcmd is in `C:\steamworks_sdk\tools\ContentBuilder\builder\steamcmd.exe`.

You don't need to copy anything into the SDK: the build files stay in this repo, and steamcmd is given their full path.

### 2. Steamworks settings (once, then publish)

In partner.steamgames.com > Plead the Fib:

1. **SteamPipe > Depots**: check the Windows depot ID is 5878611 and its OS is Windows. If the ID differs, change it in both `.vdf` files (the `"5878611"` lines) and rename `depot_build_5878611.vdf` to match.
2. **Installation > General Installation > Launch Options**: add one with Executable `PleadTheFib.exe`, Operating System **Windows**.
3. **SteamPipe > Depots**: make sure the depot is included in your packages (the store package and the developer comp package), otherwise nobody receives the files.
4. **Publish** tab > **Prepare for Publishing** > **Publish to Steam**. Settings changes do nothing until they're published.

---

## Every upload

### 1. Export the game

1. Godot: **Project > Export > Windows Desktop**.
2. Untick **Export With Debug** (release builds talk to the Railway server).
3. Save as `Desktop\courtroomsim\exe\PleadTheFib.exe`.
4. Look in that folder: delete anything that shouldn't ship (for example old `CourtOfLies.*` files). The two GodotSteam DLLs (`libgodotsteam...x86_64.dll`, `steam_api64.dll`) must be there.

### 2. Upload with steamcmd

Open **Command Prompt** (cmd.exe) and run, with your own username and the real path to this repo:

```
C:\steamworks_sdk\tools\ContentBuilder\builder\steamcmd.exe +login YOUR_STEAM_USERNAME +run_app_build "C:\Users\gaspe\Desktop\courtroomsim\courtroomsim\steam\app_build_5878610.vdf" +quit
```

- steamcmd asks for your password, and the first time also a **Steam Guard** code (email or phone app). Type them in; they are never saved in this repo.
- Use an account that has **Edit App Metadata** and **Publish App Changes To Steam** permissions for the app.
- The first run downloads steamcmd updates and takes a while.
- It ends with `Successfully finished AppID 5878610 build (BuildID 1234567)`. Note the BuildID.
- Logs land in `steam\output\`.

**Dry run:** set `"Preview" "1"` in `app_build_5878610.vdf` to see what would be uploaded without uploading anything. Set it back to `"0"` for the real upload.

### 3. Set the build live (by hand)

The upload alone changes nothing for players. In partner.steamgames.com > Plead the Fib > **SteamPipe > Builds**:

**Private `playtest` branch (do this first)**

1. On the Builds page, click **Create new branch** (or "Manage branches").
2. Name it `playtest`, and set a **password**. Players enter it under the game's Properties > Betas in Steam, so only people you give it to can get the build.
3. Find your new BuildID in the list. In its **Set build live on branch...** dropdown choose `playtest`, click **Preview Change**, then **Set build live now**.
4. Testers: Steam Library > right-click Plead the Fib > **Properties > Betas**, type the password, **Check code**, then pick `playtest` in the dropdown. Steam downloads the build.

**Default branch (what everyone gets)**

1. Same Builds page: find the BuildID, choose `default` in **Set build live on branch...**, **Preview Change**, **Set build live now**.
2. Before release, only accounts that own the app (you, and anyone with a developer key) can download it.

To roll back, set an older BuildID live on the branch the same way.

---

## Quick checklist

- [ ] Exported a **release** build to `Desktop\courtroomsim\exe\`, no stray files
- [ ] Ran steamcmd, got "Successfully finished" + a BuildID
- [ ] Set the BuildID live on `playtest`, installed it through Steam, it starts and connects
- [ ] Only then: set it live on `default`

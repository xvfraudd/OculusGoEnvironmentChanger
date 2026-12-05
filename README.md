# OculusGoEnvironmentChanger
![](https://raw.githubusercontent.com/xvfraudd/OculusGoEnvironmentChanger/refs/heads/main/thumb.png)

A crappy little Python script that lets you create environments and install them onto your Oculus Go headset.

## Requirements
- A rooted Oculus Go
- Python 3.10+
- ADB (install from your package manager, or [from here](https://developer.android.com/tools/adb))
- PVRTexToolCLI is required if you intend to create environments, and can be downloaded at [https://developer.imaginationtech.com/downloads/](https://developer.imaginationtech.com/downloads/)

## How to use
Download/clone the repository, and execute the main.py file.
```
usage: main.py [-h] [-r | -k USE_KTX] [-o OUTPUT] [--skip-permissions] [--test-only]

Oculus Go environment changer

options:
  -h, --help            show this help message and exit
  -r, --reset           Reset to the default NUX environment.
  -k, --use-ktx USE_KTX
                        Use a pre-existing ktx cubemap.
  -o, --output OUTPUT   The file name to use for the ktx cubemap.
  --skip-permissions    Skip modifying database file permissions. If this fucks something up, you're on your own.
  --test-only           Don't push anything to the headset.
```
### Creating an environment
To create an environment, you must have all six faces of the cubemap (`px.png`, `nx.png`, `py.png`, `ny.png`, `pz.png`, `nz.png`) in this folder. By default, the file name is `cube.ktx`. You can use `--output` to change this.

### Installing an environment
To install an environment someone else created, you must have the ktx cubemap in the folder.
- I have a **.ktx** cubemap!
    - Point to it with `--use-ktx`. *This works without PVRTexToolCLI.*
- I have one or more PNGs/JPEGs/WEBPs/etc. of a cubemap!
    - If it's a strip or cross, split it into its faces (tools for this exist).
    - Then, follow the environment creation process above. You **will** need PVRTexToolCLI.

### Resetting the environment
To revert to the NUX environment, you can use `--reset`. *This works without PVRTexToolCLI.*

## Project Testing
This project was tested on Linux with a rooted 32GB Oculus Go with OpenPacific & OculusGone. I can't personally confirm that this works on a run-of-the-mill rooted headset without these tweaks, or on a Windows or macOS machine, but it *should*. If not, please create an issue, and I'll do my best to help.

## AI Disclosure
Artificial Intelligence models were used to *identify*, not solve, bugs in the script.
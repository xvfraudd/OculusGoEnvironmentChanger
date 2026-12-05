import shutil, subprocess, os, sys, sqlite3, argparse, re

if not (3, 10) <= sys.version_info[:2]:
    sys.exit("Python 3.10 or newer is required to use this script.")

parser = argparse.ArgumentParser(description="Oculus Go environment changer")
resetter = parser.add_mutually_exclusive_group()
resetter.add_argument("-r", "--reset", action="store_true", help="Reset to the default NUX environment.")
resetter.add_argument("-k", "--use-ktx", default=None, help="Use a pre-existing ktx cubemap.")
parser.add_argument("-o", "--output", default="cube.ktx", help="The file name to use for the created ktx cubemap.")
parser.add_argument("--skip-permissions", action="store_true", help="Skip modifying database file permissions. If this fucks something up, you're on your own.")
parser.add_argument("--test-only", action="store_true", help="Don't push anything to the headset.")
args = parser.parse_args()

ktx_gen = not args.reset and not args.use_ktx

if not args.output.endswith(".ktx"):
    sys.exit("--output argument must have the .ktx file extension.")
if not re.fullmatch(r"[A-Za-z0-9._][A-Za-z0-9._\- ]*", args.output):
    sys.exit("--output argument must be file-safe. No directories.")

if args.use_ktx != None:
    if not args.use_ktx.endswith(".ktx"):
        sys.exit("--use-ktx argument must have the .ktx file extension.")
    if not os.path.isfile(args.use_ktx):
        if os.path.isdir(args.use_ktx):
            sys.exit(f"\"{args.use_ktx}\" exists as a folder. Please move or delete the folder.")
        else:
            sys.exit("--use-ktx argument does not exist.")

def make_backup(filename: str) -> None:
    if not os.path.isdir("backups"):
        if not os.path.exists("backups"):
            os.mkdir("backups")
        else:
            sys.exit(f"\"backups\" exists as a file. Please move or delete the file so a folder can be created.")
    if not os.path.isfile(filename):
        sys.exit(f"File \"{filename}\" doesn't exist anymore!")
    if not os.path.exists(os.path.join("backups", f"{filename}.bak")):
        shutil.copy(filename, os.path.join("backups", f"{filename}.bak"))
        print(f"Created backup at backups/{filename}.bak")
        return
    x = 1
    while True:
        if not os.path.exists(os.path.join("backups", f"{filename}.bak.{x}")):
            shutil.copy(filename, os.path.join("backups", f"{filename}.bak.{x}"))
            print(f"Created backup at backups/{filename}.bak.{x}")
            return
        x += 1

def db_do_thingy(filename: str, path: str) -> None:
    if not os.path.isfile(filename):
        sys.exit(f"Database file {filename} must exist to be written to.")
    conn = sqlite3.connect(filename)
    cursor = conn.cursor()
    cursor.execute("UPDATE keys_table SET value = ? WHERE ns = 'user_settings' AND key = 'environment_selected'", (path,))
    if cursor.rowcount != 1:
        conn.close()
        sys.exit(f"environment_selected wasn't present or existed multiple times in {filename}.")
    conn.commit()
    conn.close()

def run(cmd, full_args: str | list | None = None, *, error: str | None = None, path_must_exist: str | None = None, failed: bool = True) -> int:
    if error == None: error = "subprocess returned an error code"
    if failed: error = f"Failed ({error})."
    x = cmd.split(" ")
    if type(full_args) == str: x.append(full_args)
    elif type(full_args) == list: x = x + full_args
    rx = subprocess.run(x).returncode
    if rx != 0: sys.exit(error)
    if path_must_exist and not os.path.exists(path_must_exist): sys.exit(error)
    return rx

def push(file: str, path: str, *, error: str | None = None) -> int:
    if not args.test_only: return run(f"adb push", [file, path], error=error)
    else: return 0

def pull(file: str, *, error: str | None = None, path_must_exist: str | None = None) -> int:
    return run(f"adb pull", file, error=error, path_must_exist=path_must_exist)

fp = None
db_fp = None
files = { # friendly names for people like me that can't tell what the hell these mean
    "px.png": "Right",
    "nx.png": "Left",
    "py.png": "Top",
    "ny.png": "Bottom",
    "pz.png": "Front",
    "nz.png": "Back"
}

if ktx_gen:
    missing = False
    for i in files:
        if not os.path.isfile(i):
            missing = True
            print(f"Missing required cubemap face: \"{i}\" ({files[i]} face)")
    if missing:
        sys.exit(1)

if not shutil.which("PVRTexToolCLI"):
    if ktx_gen: sys.exit("PVRTexToolCLI must be installed. Do not create an issue for this. You can find the downloads at https://developer.imaginationtech.com/downloads/")
    else: print("WARNING: PVRTexToolCLI is not installed. Without it, FUNCTIONALITY OF THIS TOOL IS LIMITED! You won't be able to create environment cubemaps. You can find the downloads at https://developer.imaginationtech.com/downloads/")
if not shutil.which("adb"):
    sys.exit("ADB must be installed. Do not create an issue for this.")

print("Waiting for device. Please connect your headset.")
run("adb wait-for-device", error="ADB failed to find your headset")
run("adb root", error="ADB root failed. Your headset must be rooted to proceed")
run("adb wait-for-device", error="ADB failed to find your headset after attempting root")
if subprocess.run("adb shell id -u".split(" "), capture_output=True, text=True).stdout.strip() != "0": sys.exit("ADB root failed. Your headset must be rooted to proceed")

if ktx_gen:
    if os.path.exists(args.output):
        if os.path.isfile(args.output):
            os.remove(args.output)
        else:
            sys.exit(f"\"{args.output}\" already exists as a folder. Please move or delete the folder so a file can be created.")
    fp = f"/sdcard/Environments/{args.output}"
    db_fp = f"file:///sdcard/Environments/{args.output}"
    run("PVRTexToolCLI -i px.png,nx.png,py.png,ny.png,pz.png,nz.png -cube -r 1024,1024 -m -f ASTC_6x6,UBN,sRGB -q astcmedium -o", args.output, error="PVRTexToolCLI did not create a file or returned an error code", path_must_exist=args.output)
    push(args.output, fp, error="ADB returned an error code while pushing the environment texture")
elif args.reset:
    db_fp = "apk://com.oculus.vrshell/assets/basics95_curved_6x6_1024_linear.ktx"
elif args.use_ktx != None:
    fp = f"/sdcard/Environments/{os.path.basename(args.use_ktx)}"
    db_fp = f"file:///sdcard/Environments/{os.path.basename(args.use_ktx)}"
    push(args.use_ktx, fp, error="ADB returned an error code while pushing the environment texture")

if os.path.isfile("user0.db"):
    print("\"user0.db\" already exists in this directory, creating a backup and pulling fresh.")
    make_backup("user0.db")
    os.remove("user0.db")
elif os.path.isdir("user0.db"):
    sys.exit(f"\"user0.db\" already exists as a folder. Please move or delete the folder so a file can be created.")

pull("/data/oculus/settings/user0.db", error="ADB did not create a file or returned an error code", path_must_exist="user0.db")

print("Creating backup of user0.db...")
make_backup("user0.db")

db_do_thingy("user0.db", db_fp)

push("user0.db", "/data/oculus/settings/user0.db", error="ADB returned an error code when pushing the modified DB")
if not args.test_only:
    if not args.skip_permissions:
        run("adb shell chown system:system /data/oculus/settings/user0.db", error="Updating permissions failed, please correct before rebooting.", failed=False)
        run("adb shell chmod 660 /data/oculus/settings/user0.db", error="Updating permissions failed, please correct before rebooting.", failed=False)
        run("adb shell restorecon /data/oculus/settings/user0.db", error="Updating permissions failed, please correct before rebooting.", failed=False)

    print("Done! Rebooting...")
    run("adb reboot", error="Reboot failed, please reboot manually (and quickly!)")
else:
    print("Test run completed.")
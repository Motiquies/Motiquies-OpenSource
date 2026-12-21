from pathlib import Path
import argparse, hashlib, os, subprocess, zipfile

parser = argparse.ArgumentParser()
for key in ("input", "sdk", "jdk", "output"):
    parser.add_argument("--" + key, type=Path, required=True)
args = parser.parse_args()
assert hashlib.sha256(args.input.read_bytes()).hexdigest() == "46bbf450d6790b2e6f20c6b272096e6b410cde00dd9deb16e50bae3a037da795"
args.output.mkdir(parents=True, exist_ok=False)
classes = args.output / "classes"
classes.mkdir()
src = Path(__file__).resolve().parent
classpath = os.pathsep.join(map(str, [classes, args.input, *sorted(args.sdk.glob("*.jar"))]))
subprocess.run([args.jdk / "javac.exe", "-encoding", "UTF-8", "--release", "21", "-proc:none", "-cp", classpath, "-d", classes, *sorted(src.glob("*.java"))], check=True)
auth = "org/xiyu/yee/xiyuslogin/manager/AuthManager.class"
helper = "org/xiyu/yee/xiyuslogin/compat/PremiumPasswordReminder.class"
target = classes / auth
target.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(args.input) as original:
    target.write_bytes(original.read(auth))
    subprocess.run([args.jdk / "java.exe", "-cp", classpath, "AddReminder", target, target], check=True)
    with zipfile.ZipFile(args.output / args.input.name, "x", zipfile.ZIP_DEFLATED) as candidate:
        for name in original.namelist():
            candidate.writestr(name, target.read_bytes() if name == auth else original.read(name))
        candidate.writestr(helper, (classes / helper).read_bytes())

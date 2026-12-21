"""Create the JAR within the workspace, avoiding EFS inherited by JDK temporary archives."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import uuid,hashlib,json
P=Path(__file__).resolve().parent;output=P/'build/motiquies-client-migration-0.3.15.jar'
# Write to a unique temp file in the workspace and swap into place only after verification.
pending=output.with_name('migration-'+uuid.uuid4().hex+'.tmp')
entries={}
# Package compiled classes and resources in sorted order, rejecting duplicate entry names.
with ZipFile(pending,'x',ZIP_DEFLATED,compresslevel=6) as z:
 z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\n\r\n')
 for base in (P/'build/classes',P/'src/main/resources'):
  for file in sorted(base.rglob('*')):
   if file.is_file():
    name=file.relative_to(base).as_posix();assert name not in entries
    entries[name]=hashlib.sha256(file.read_bytes()).hexdigest();z.write(file,name)
# Reopen the temp JAR and verify CRC plus every entry digest before replacing the target.
with ZipFile(pending) as z:
 assert z.testzip() is None
 for name,digest in entries.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
# Same-directory replace avoids exposing a partially written JAR.
pending.replace(output)
print(json.dumps({'jar':str(output),'bytes':output.stat().st_size,'verified_entries':len(entries),'sha256':hashlib.sha256(output.read_bytes()).hexdigest()}))

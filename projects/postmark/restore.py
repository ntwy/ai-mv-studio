"""Install a verified Postmark workshop from a GitHub release or an offline folder.

Run python restore.py ../Postmark --set first for the self-contained scene.
No third-party Python packages or GitHub credentials required.
"""
from __future__ import annotations
import argparse
import hashlib
import http.client
import json
from pathlib import Path, PurePosixPath
import os
import re
import shutil
import sys
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from zipfile import ZipFile, BadZipFile

CHUNK=1024*1024
ORIGIN="https://github.com/ntwy/ai-mv-studio/releases/download/"
INDEX=Path(__file__).with_name("release.json")


def check(ok,message):
    if not ok:
        raise ValueError(message)


def sha(path):
    h=hashlib.sha256()
    with path.open("rb")as file:
        for data in iter(lambda:file.read(4*CHUNK),b""):
            h.update(data)
    return h.hexdigest()


def safe(rel):
    check(isinstance(rel,str) and re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_./-]*",rel)
          and all(x and not x.endswith(".") for x in rel.split("/")), "Unexpected package path")
    return PurePosixPath(rel)


def local(root,relative):
    p=root/safe(relative)
    check(p.resolve().is_relative_to(root),f"External link in {relative}")
    test=p
    while test!=root:
        check(not test.is_symlink() and not getattr(test,"is_junction",lambda:False)(),f"File link at {test.name}")
        test=test.parent
    return p


def verify(file,record):
    check(file.is_file(),f"Missing {file}")
    check(file.stat().st_size==record["size"],f"Different file length at {file}. Kept it unchanged.")
    check(sha(file)==record["sha256"],f"Checksum mismatch at {file}. Kept it unchanged.")


def read_set(level):
    index=json.loads(INDEX.read_text("utf-8-sig"))
    check(index["schema"]==1 and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+",index["tag"]),"Unknown release")
    selected=index["sets"][level]
    assets={r["asset"]:r for r in index["assets"]}
    check(len(assets)==len(index["assets"]),"Duplicate release file")
    records=[assets[n] for n in selected]
    paths=set()
    for record in records:
        check(len(safe(record["asset"]).parts)==1,"Bad download name")
        for rel,item in members(record).items():
            safe(rel)
            check(rel.casefold() not in paths,f"Duplicate file {rel}")
            paths.add(rel.casefold())
            check(0<item["size"]<2**31 and re.fullmatch("[0-9a-f]{64}",item["sha256"]),f"Bad index for {rel}")
    return index["tag"],records


def members(row):
    return row["entries"] if "entries" in row else {row["output"]:row}


def download(tag,record,cache,offline):
    path=local(cache,record["asset"])
    if path.exists() or offline:
        verify(path,record)
        return path
    tmp=local(cache,record["asset"]+".part")
    source=ORIGIN+tag+"/"+record["asset"]
    expected=record["size"]
    for attempt in range(4):
        pos=tmp.stat().st_size if tmp.is_file() else 0
        if pos==expected:
            break
        check(pos<expected,f"Unexpected partial length, inspect {tmp.name} in the cache")
        headers={"User-Agent":"ntwy/ai-mv-studio-postmark","Accept-Encoding":"identity"}
        if pos:
            headers["Range"]=f"bytes={pos}-"
        try:
            req=Request(source,headers=headers)
            with urlopen(req,timeout=90)as res:
                check(res.url.startswith("https://"),"HTTPS required")
                if res.status==206:
                    check(res.getheader("Content-Range","").startswith(f"bytes {pos}-"),"Resume position mismatch")
                elif res.status==200:
                    check(not pos,"The server cannot resume. Keep the partial and choose a new cache folder.")
                else:
                    raise ValueError("Unexpected response status")
                with tmp.open("ab" if pos else "xb")as out:
                    last=pos//(32*CHUNK)
                    for block in iter(lambda:res.read(CHUNK),b""):
                        check(pos+len(block)<=expected,"Received more bytes than expected")
                        out.write(block)
                        pos+=len(block)
                        if pos//(32*CHUNK)>last:
                            print(f"  {100*pos/expected:.0f}%",flush=True)
                            last=pos//(32*CHUNK)
            if pos==expected:
                break
        except (OSError,http.client.IncompleteRead) as exc:
            if attempt==3 or isinstance(exc,HTTPError) and exc.code in (401,403,404):
                raise
            print("Download interrupted. Retrying from the last complete block.",flush=True)
        time.sleep(2**attempt)
    verify(tmp,record)
    check(not path.exists(),"Cache changed during download")
    tmp.rename(path)
    return path


def store(stream,target,record):
    # A staged file is checked before it can become an editable part of the installation.
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent,prefix=".import-")as tmp:
        f=Path(tmp)/"incoming"
        with f.open("xb")as dest:
            shutil.copyfileobj(stream,dest,CHUNK)
        verify(f,record)
        if target.exists():
            verify(target,record)
            return
        try:
            os.link(f,target)
        except FileExistsError:
            verify(target,record)
        except OSError:
            # Some removable filesystems do not support hard links.
            with target.open("xb")as dest, f.open("rb")as stream:
                shutil.copyfileobj(stream,dest,CHUNK)
            verify(target,record)


def install(dest,cache,tag,record,offline=False,check_only=False):
    todo=[]
    for rel,item in members(record).items():
        f=local(dest,rel)
        if f.exists() or check_only:
            verify(f,item)
        else:
            todo.append((rel,item))
    if not todo:
        return
    file=download(tag,record,cache,offline)
    if "output" in record:
        with file.open("rb")as f:
            store(f,local(dest,record["output"]),record)
        return
    with ZipFile(file)as archive:
        check(sorted(archive.namelist())==sorted("Postmark/"+name for name in record["entries"]),
              f"Unexpected ZIP directory {file.name}")
        for name,entry in todo:
            member=archive.getinfo("Postmark/"+name)
            check(member.file_size==entry["size"],f"Member length mismatch for {name}")
            with archive.open(member)as src:
                store(src,local(dest,name),entry)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination",type=Path,help="Project root. Use the same folder again to add another set.")
    ap.add_argument("--set",choices=["first","film","models","compare","workshop","master","all"],default="first")
    ap.add_argument("--cache",type=Path,help="Transfer folder with original release filenames")
    ap.add_argument("--offline",action="store_true",help="Use local archives and passes only")
    ap.add_argument("--check",action="store_true",help="Only inspect an installation. Never download or write.")
    ap.add_argument("--list",action="store_true",help="Print filenames, download size and space, then exit.")
    a=ap.parse_args()
    dest=a.destination.resolve()
    cache=a.cache.resolve() if a.cache else dest.parent/"Postmark-Downloads"
    check(dest!=cache,"Choose separate folders for downloads and editable files.")
    tag,records=read_set(a.set)
    top=sum(p["size"] for p in records)
    count=sum(len(members(p)) for p in records)
    full=sum(v["size"] for p in records for v in members(p).values())
    print(f"{tag} / {a.set}   {top/1e6:.1f} MB download + {full/1e6:.1f} MB project   {count} files")
    if a.list:
        for row in records:
            print(f'  {row["asset"]:<36} {row["size"]/1e6:7.1f} MB')
        return
    if not a.check:
        dest.mkdir(exist_ok=True,parents=True)
        if not a.offline:
            cache.mkdir(exist_ok=True,parents=True)
    for i,record in enumerate(records,1):
        print(f'[{i}/{len(records)}] {record["asset"]}', flush=True)
        install(dest,cache,tag,record,a.offline,a.check)
    print("Verified",count,"files at",dest)
    print("Start with FOOTFALL.md")


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,BadZipFile,http.client.IncompleteRead) as exc:
        print("Stopped.",exc,file=sys.stderr)
        sys.exit(2)

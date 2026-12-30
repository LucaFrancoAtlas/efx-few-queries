"""Recompute the finite checks. No external Python dependencies for the mathematics."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def run(cmd, ref):
    print('Running',ref,flush=True)
    job=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    if job.returncode:
        print(job.stdout[-2000:],file=sys.stderr)
        raise RuntimeError(f'{ref} exited {job.returncode}')
    reference=(ROOT/ref).read_text(encoding='utf-8')
    if job.stdout!=reference:
        print(job.stdout,file=sys.stderr)
        raise ValueError(f'output differs from {ref}')
    print('Matched',ref,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    for entry in (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest,name=entry.split('  ',1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('checksum differs for '+name)
    print('Checksums matched.',flush=True)
    cpp=os.environ.get('CXX') or shutil.which('g++') or shutil.which('clang++')
    if not cpp:
        raise RuntimeError('C++17 compiler missing, set CXX')
    with tempfile.TemporaryDirectory() as work:
        exe=Path(work)/('groups.exe' if os.name=='nt' else 'groups')
        subprocess.run([cpp,'-std=c++17','-O3','groups/groups.cpp','-o',str(exe)],cwd=ROOT,check=True)
        py=[sys.executable,'-B']
        jobs=[(py+['checks/reserve.py'],'results/reserve.txt'),
              ([str(exe),'--extended'],'groups/groups.txt'),
              (py+['bases/check.py'],'bases/results.txt'),
              (py+['checks/controls.py'],'results/controls.txt'),
              (py+['checks/boundary.py'],'results/boundary.txt'),
              (py+['checks/adaptive.py'],'results/adaptive.txt')]
        with ThreadPoolExecutor(max_workers=3) as pool:
            tasks=[pool.submit(run,cmd,ref) for cmd,ref in jobs]
            for t in tasks:
                t.result()
    print('PASS. All requested runs completed and matched.')

if __name__=='__main__':
    try:
        main()
    except (Exception, KeyboardInterrupt) as ex:
        print('INCOMPLETE OR MISMATCH. Unverified cases are UNKNOWN.',file=sys.stderr)
        print(str(ex),file=sys.stderr)
        sys.exit(1)

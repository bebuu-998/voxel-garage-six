import os,sys,json,struct,re,subprocess,shutil,tempfile,concurrent.futures,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
home=Path.home()
TR=ROOT/'trials'
RATTLE=os.environ.get('RATTLE_HOME',str(home/'.local/share/rattle/3237c14-1/rattle'))
BLOOD=os.environ.get('BLOOD_HOME',str(home/'.cache/race-pixels/blood'))
RUST=os.environ.get('RUSTC',str(home/'.local/share/rattle/rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin/rustc'))
LIBS=os.environ.get('BLOOD_USR','/usr')
BOX='bwrap --unshare-all --clearenv --die-with-parent --new-session --proc /proc --dev /dev --tmpfs /tmp'.split()
USR=['--ro-bind','/usr/lib','/hostlib','--ro-bind',LIBS,'/usr','--ro-bind','/usr/lib64','/usr/lib64']+'--symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --setenv HOME /tmp --setenv PATH /usr/bin:/bin --setenv LC_ALL C'.split()

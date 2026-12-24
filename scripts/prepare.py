#!/usr/bin/env python3
import pathlib,subprocess,sys,re,shutil,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import menu
repo=pathlib.Path(__file__).resolve().parents[1];src=pathlib.Path(sys.argv[1]).resolve();device=sys.argv[2]
assert device in ('4ge','2p5g')
def git(*args,check=True,**kw):return subprocess.run(['git','-C',str(src),*args],check=check,**kw)
patch=(repo/'patches/kernel-6.18.70.patch').read_text()
# Apply each file separately, accepting only an already-applied change or absent deleted file.
for part in re.split(r'(?=^diff --git )',patch,flags=re.M):
 if not part.strip():continue
 path=re.match(r'diff --git a/(\S+) b/(\S+)',part)[1]
 if 'deleted file mode' in part and not (src/path).exists():continue
 data=part.encode()
 if git('apply','--check','-',input=data,check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:git('apply','-',input=data)
 elif git('apply','--reverse','--check','-',input=data,check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:print('Already applied:',path)
 else:raise SystemExit('Upstream changed; review compatibility patch: '+path)
for name in ('helloworld','easytier-custom'):
 shutil.copytree(repo/'package'/name,src/'package'/name,dirs_exist_ok=True)
for pkg in ('luci-app-maofan','luci-theme-maofan','maofan-data','maofan-stun'):
 assert (src/'package/maofan'/pkg/'Makefile').is_file(), 'MaoFan release package missing: '+pkg
shutil.copytree(repo/'files',src/'files',dirs_exist_ok=True)
shutil.copy2(repo/'patches/999-linux-6.18.67-wireless-event-flush.patch',src/'package/kernel/mac80211/patches/subsys/')
plan=menu.apply(src)
assert not (set(plan['removed']) & {x['path'] for x in plan['second_level']})
s=(repo/f'configs/tyfza1_{device}.config').read_text()
goroot=subprocess.check_output(['go','env','GOROOT'],text=True).strip()
s=re.sub(r'^CONFIG_GOLANG_EXTERNAL_BOOTSTRAP_ROOT=.*$',f'CONFIG_GOLANG_EXTERNAL_BOOTSTRAP_ROOT="{goroot}"',s,flags=re.M)
s+='\nCONFIG_DEVEL=y\nCONFIG_CCACHE=y\n'
(src/'.config').write_text(s)
subprocess.run(['make','-C',str(src),'defconfig'],check=True)
config=(src/'.config').read_text()
for key in [f'TARGET_taurus_generic_DEVICE_tianyi_tyfza1_{device}',*[f'PACKAGE_{p}' for p in ['luci-app-ssr-plus','shadowsocksr-libev-ssr-redir','luci-app-easytier','easytier','luci-app-ddns','luci-app-acme','acme-acmesh-dnsapi','luci-theme-maofan','luci-app-maofan','maofan-data','maofan-stun','kmod-rtl9617c-wfo']]]:
 if f'CONFIG_{key}=y\n' not in config:raise SystemExit('Required configuration missing: '+key)

import pathlib,subprocess,hashlib,json,sys,re
src=pathlib.Path(sys.argv[1]).resolve();device=sys.argv[2];base=src.parent/('verify-'+device);base.mkdir(exist_ok=True);f=src/'bin/targets/taurus/generic'/f'immortalwrt-taurus-generic-tianyi_tyfza1_{device}-squashfs-sysupgrade.itb'
def prop(node,key):return int(subprocess.check_output(['fdtget','-t','x',str(f),node,key]),16)
with f.open('rb') as h:
 for name,out in [('rootfs-1','verified-rootfs.squashfs'),('fdt-1','verified-device.dtb')]:
  node='/images/'+name;h.seek(prop(node,'data-position'));(base/out).write_bytes(h.read(prop(node,'data-size')))
compat=subprocess.check_output(['fdtget',str(base/'verified-device.dtb'),'/','compatible']).decode().strip();assert f'tianyi,tyfza1-{device}' in compat
subprocess.run([str(src/'staging_dir/host/bin/unsquashfs4'),'-f','-d',str(base/'verified-rootfs'),str(base/'verified-rootfs.squashfs')],check=True,stdout=subprocess.DEVNULL)
r=base/'verified-rootfs';assert (r/'etc/shadow').read_text().splitlines()[0].split(':')[1]==''
for a,b in [('www/luci-static/resources/maofan/dashboard.js','package/maofan/luci-app-maofan/htdocs/luci-static/resources/maofan/dashboard.js'),('www/luci-static/resources/maofan/overlays.js','package/maofan/luci-app-maofan/htdocs/luci-static/resources/maofan/overlays.js'),('usr/share/maofan/snapshot.uc','package/maofan/maofan-data/root/usr/share/maofan/snapshot.uc')]:
 assert (r/a).read_bytes()==(src/b).read_bytes();print(a,hashlib.sha256((r/a).read_bytes()).hexdigest())
for p in ['usr/bin/easytier-core','usr/bin/easytier-cli','usr/bin/ssr-redir','usr/bin/xray','usr/lib/acme/client/acme.sh','usr/lib/ddns/dynamic_dns_functions.sh','etc/uci-defaults/99-zz-tyfza1-custom']:assert (r/p).is_file(),p
assert '/luci-static/maofan' in (r/'etc/uci-defaults/99-zz-tyfza1-custom').read_text()
assets=src/'package/maofan/luci-app-maofan/htdocs/luci-static/resources/maofan-home-revisions/oui'
for asset in assets.iterdir():
 if asset.is_file():assert (r/'www/luci-static/resources/maofan-home-revisions/oui'/asset.name).read_bytes()==asset.read_bytes()
assert len(list(assets.glob('*.svg'))) == 45
plan=json.loads((src/'menu-plan.json').read_text())
assert [x['han_count'] for x in plan['second_level']]==sorted(x['han_count'] for x in plan['second_level'])
merged={}
for p in sorted((r/'usr/share/luci/menu.d').glob('*.json')):
 merged.update(json.loads(re.sub(r',(\s*[}\]])',r'\1',p.read_text())))
for k in plan['removed']:assert k not in merged,k
for rel in plan['removed_views']:
 view=rel.split('/resources/view/',1)[-1]
 assert not (r/'www/luci-static/resources/view'/(view if view.endswith('.js') else view+'.js')).is_file(),view
for item in plan['second_level']:
 spec=merged.get(item['path'])
 if isinstance(spec,dict) and 'order' in spec:assert spec['order']==item['order'],(item['path'],spec['order'],item['order'])
print('PASS: model DTB, blank root password, Maofan 1.3.2 patched assets, OUI icons, requested applications, LuCI menu customization')

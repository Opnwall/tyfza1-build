# TYFZA1 自动编译（四千兆 + 2.5G）

基于 [crysister/rtl9617c-immortalwrt](https://github.com/crysister/rtl9617c-immortalwrt) master，统一配置两款 TYFZA1；设备树不同，分别生成对应镜像。

| 版本 | 设备符号 | 成品包 |
| --- | --- | --- |
| 四千兆 | tianyi_tyfza1_4ge | TYFZA1-4ge-*.zip |
| 2.5G | tianyi_tyfza1_2p5g | TYFZA1-2p5g-*.zip |

每天北京时间 00:00 自动同步源码编译，也可在 Actions → Build TYFZA1 (4GE + 2.5G) → Run workflow 手动运行。source_ref 可指定分支或提交；关闭 publish_release 时只保存 Actions 产物。修改配置、插件或工作流推送到 main 也会触发编译。

## 固件内容

- Linux 6.18.70，含为该内核维护的兼容补丁。
- SSR Plus+（SSR 客户端、Xray）、EasyTier 2.7.2、DDNS（Cloudflare / DNSPod）、ACME（含 DNS API）。
- 猫饭主题每次编译从上游最新 Release 自动拉取（`luci-app-maofan` / `luci-theme-maofan` / `maofan-data` / `maofan-stun`），不再集成本地补丁。
- PON / PE / QoS 管理、双频 Wi-Fi 与 WFO。
- 编译期裁剪 LuCI 菜单：移除 `rtl9617c_pe`、`rtl9617c_qos_v2`、`rtl9617c_offload`、`rtl9617c_vpn`、`rtl9617c_mirror`、`rtl9617c_audit` 及「系统 > 插件」(`admin/system/plugins`) 对应的菜单、视图与跳转链接；其余二级菜单按中文标题汉字数升序排列（含 Lua 控制器菜单），排序清单见 `menu-plan.json`。
- 默认 192.168.1.1，root，密码为空；保留配置升级沿用原密码。

## 产物与验证

两款同时成功后发布一个 Release，分别提供两个 ZIP，保留最近三次 tyfza1- 发布。每包包含升级镜像、内存恢复镜像、包清单、最终配置、实际源码提交和 SHA256SUMS。

脚本会从最终 FIT 中提取设备树和根文件系统，检查机型、空 root 密码、指定插件、默认主题以及猫饭最新 Release 资源一致性。编译和静态镜像检查不能替代实机测试。

使用对应型号的 squashfs-sysupgrade.itb，需配套论坛 rtl9617c/taurus 引导和独立 factory 卷。旧 PonWRT 分区布局不能直接强制跨刷。initramfs-recovery.itb 用于兼容引导器的内存恢复。

## 更新方式

源码默认跟随 master；内核兼容补丁与插件留在本仓库维护，猫饭主题每次编译从上游最新 Release 自动拉取，不再使用本地补丁。补丁只在可干净应用或已被应用时接受，无法确认兼容性就停止构建并保留日志，不自动跳过。

目录：configs 为两款配置，package 为共用插件，files 为默认设置，patches 为内核兼容补丁，scripts 为准备及镜像验证脚本。下载和 ccache 缓存按机型区分，日志保留 7 天，Actions 固件产物保留 14 天。

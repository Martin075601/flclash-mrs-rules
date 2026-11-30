# FlClash mihomo MRS 规则集

mihomo (`format: mrs` / 二进制) 格式的 Clash 规则集，由公开规则源
[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)
转换而来。

- 共 40 个文件：26 个 `domain` 规则集 + 14 个 `ipcidr` 规则集
- 用途：在 FlClash / mihomo 中作为 `rule-providers` 远程引用
- 本仓库**不包含任何代理节点、账号或密钥**

命名规则：`<规则集名>_D.mrs` 为域名类，`<规则集名>_I.mrs` 为 IP 类。

## 定时刷新 PanVod 和 ResourceSite

每周一 03:00 UTC 由 Linux 主机上的 `flclash-mrs-refresh.timer` 运行。
`deploy/run-refresh.sh` 使用 mihomo 1.19.34 生成并校验三份规则，有变化时才提交到 `main`。
生产主机用仓库专用写入 deploy key，限定为此仓库，固定 GitHub SSH 主机公钥。

手动验证可执行 `sudo -u flclash-rules /opt/flclash-mrs-refresh/run-refresh.sh --verify-only`。
校验成功后可通过 `systemctl start flclash-mrs-refresh.service` 提前发布。
同一次发布只更新这三份 MRS，原有订阅地址继续使用。

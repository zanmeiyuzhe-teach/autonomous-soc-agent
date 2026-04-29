"""生成MITRE ATT&CK简化数据文件"""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "app" / "data" / "mitre_attack"

techniques = []

def add(id, name, tactic, desc, detect, platforms, subs=None, sub=False):
    techniques.append({
        "id": id, "name": name, "tactic": tactic,
        "description": desc, "detection": detect,
        "platforms": platforms, "sub_techniques": subs or [],
        "url": f"https://attack.mitre.org/techniques/{id.replace('.','/')}",
        "is_subtechnique": sub
    })

# 侦察
add("T1595.001","Active Scanning: Scanning IP Blocks","reconnaissance","攻击者通过扫描IP块发现目标","监控大规模端口扫描","W,L,M",sub=True)
add("T1595","Active Scanning","reconnaissance","攻击者主动扫描目标","监控异常扫描行为","W,L,M",["T1595.001"])
add("T1592.001","Search Victim-Owned Websites: Social Media","reconnaissance","攻击者搜索目标社交媒体信息","无法直接检测","W,L,M",sub=True)
add("T1589","Gather Victim Identity Information","reconnaissance","攻击者收集目标身份信息","无法直接检测","W,L,M")
add("T1598","Phishing for Information","reconnaissance","攻击者通过钓鱼收集信息","监控可疑邮件查询","W,L,M")

# 资源开发
add("T1583.001","Acquire Infrastructure: Domains","resource-development","攻击者获取域名用于C2","监控相似域名注册","W,L,M",sub=True)
add("T1587.001","Develop Capabilities: Malware","resource-development","攻击者开发恶意软件","无法直接检测","W,L,M",sub=True)
add("T1588.002","Obtain Capabilities: Tool","resource-development","攻击者获取攻击工具","关注工具下载行为","W,L,M",sub=True)

# 初始访问
add("T1566.001","Spearphishing Attachment","initial-access","攻击者通过恶意附件的鱼叉钓鱼邮件入侵","监控邮件附件恶意宏和可执行文件；部署邮件沙箱","W,Ma",sub=True)
add("T1566.002","Spearphishing Link","initial-access","攻击者通过恶意链接的鱼叉钓鱼邮件入侵","监控可疑链接；URL过滤","W,L,M",sub=True)
add("T1566","Phishing","initial-access","攻击者使用钓鱼获取初始访问","邮件安全过滤","W,L,M",["T1566.001","T1566.002"])
add("T1189","Drive-by Compromise","initial-access","攻击者通过恶意网站入侵","监控浏览器异常行为","W,L,M")
add("T1190","Exploit Public-Facing Application","initial-access","攻击者利用公开应用漏洞入侵","WAF日志分析","W,L,M")
add("T1078.001","Valid Accounts: Default Accounts","initial-access","攻击者利用默认账户入侵","监控默认账户异常登录","W,L,M",sub=True)
add("T1195.002","Supply Chain Compromise: Software","initial-access","攻击者通过软件供应链入侵","监控更新异常来源","W,L,M",sub=True)

# 执行
add("T1059","Command and Scripting Interpreter","execution","攻击者利用命令脚本解释器执行恶意代码","监控命令行异常行为；启用PS脚本块日志","W,L,M",["T1059.001","T1059.002","T1059.003","T1059.005","T1059.006"])
add("T1059.001","PowerShell","execution","攻击者利用PowerShell执行恶意命令，包括编码命令规避检测","启用PS脚本块日志(4104)；监控-enc参数","W",sub=True)
add("T1059.002","JavaScript","execution","攻击者利用JavaScript执行恶意代码","监控异常JS执行","W,L,M",sub=True)
add("T1059.003","Python","execution","攻击者利用Python脚本执行恶意操作","监控异常Python执行","W,L,M",sub=True)
add("T1059.005","Visual Basic","execution","攻击者利用VBScript/VBA宏执行恶意代码","监控Office宏执行","W",sub=True)
add("T1059.006","Bash","execution","攻击者利用Bash shell执行恶意命令","监控Linux异常Bash执行","L,M",sub=True)
add("T1204.002","Malicious File Execution","execution","攻击者诱骗用户执行恶意文件(如宏文档)","监控Office宏执行行为","W,Ma",sub=True)
add("T1204.001","Malicious Link Execution","execution","攻击者诱骗用户点击恶意链接","监控可疑链接点击","W,L,M",sub=True)
add("T1569","System Services","execution","攻击者利用系统服务执行恶意代码","监控异常服务创建","W,L")
add("T1047","WMI","execution","攻击者利用WMI远程执行命令","监控WMI远程连接","W")

# 持久化
add("T1547","Boot or Logon Autostart Execution","persistence","攻击者配置系统启动时自动执行恶意代码","监控注册表Run键修改","W,L,M",["T1547.001"])
add("T1547.001","Registry Run Keys","persistence","攻击者通过注册表Run键实现持久化","监控HKLM/HKCU Run键修改","W",sub=True)
add("T1053","Scheduled Task/Job","persistence","攻击者利用计划任务持久化和定时执行","监控schtasks异常使用","W,L,M",["T1053.005"])
add("T1053.005","Scheduled Task","persistence","攻击者利用Windows计划任务持久化","监控计划任务异常创建","W",sub=True)
add("T1546.003","WMI Event Subscription","persistence","攻击者利用WMI事件订阅持久化","监控WMI事件订阅异常创建","W",sub=True)
add("T1543.003","Windows Service","persistence","攻击者创建/修改Windows服务持久化","监控异常服务创建","W",sub=True)
add("T1136.001","Create Account: Local Account","persistence","攻击者创建本地账户持久化","监控异常本地账户创建","W",sub=True)
add("T1098","Account Manipulation","persistence","攻击者修改账户属性持久化","监控账户属性异常修改","W,L,M")

# 权限提升
add("T1548","Abuse Elevation Control Mechanism","privilege-escalation","攻击者利用权限提升机制获取更高权限","监控UAC绕过和令牌操纵","W,L,M",["T1548.002"])
add("T1548.002","Bypass User Account Control","privilege-escalation","攻击者绕过UAC获取管理员权限","监控UAC绕过注册表修改","W",sub=True)
add("T1068","Exploitation for Privilege Escalation","privilege-escalation","攻击者利用漏洞权限提升","监控特权提升漏洞利用","W,L,M")
add("T1078","Valid Accounts","privilege-escalation","攻击者利用窃取凭据权限提升","监控异常账户登录","W,L,M,C",["T1078.001","T1078.002"])
add("T1078.002","Valid Accounts: Domain Accounts","privilege-escalation","攻击者利用域账户凭据权限提升","监控域账户异常认证","W",sub=True)

# 防御规避
add("T1055","Process Injection","defense-evasion","攻击者将恶意代码注入合法进程规避检测","监控VirtualAllocEx/CreateRemoteThread/WriteProcessMemory","W,L,M",["T1055.001","T1055.003"])
add("T1055.001","DLL Injection","defense-evasion","攻击者通过DLL注入加载恶意代码到合法进程","监控LoadLibrary异常调用","W",sub=True)
add("T1055.003","Thread Execution Hijacking","defense-evasion","攻击者劫持线程执行恶意代码","监控SetThreadContext异常调用","W",sub=True)
add("T1070.004","File Deletion","defense-evasion","攻击者删除恶意文件规避检测","监控异常文件删除","W,L,M",sub=True)
add("T1070.001","Clear Windows Event Logs","defense-evasion","攻击者清除事件日志规避检测","监控wevtutil cl命令","W",sub=True)
add("T1562.001","Disable Security Tools","defense-evasion","攻击者禁用安全工具规避检测","监控安全工具进程异常终止","W",sub=True)
add("T1027","Obfuscated Files or Information","defense-evasion","攻击者混淆恶意代码规避检测","监控编码混淆脚本执行","W,L,M")
add("T1574.002","DLL Side-Loading","defense-evasion","攻击者通过DLL侧载执行恶意代码","监控异常DLL加载路径","W",sub=True)

# 凭据访问
add("T1003","OS Credential Dumping","credential-access","攻击者从系统提取凭据用于横向移动","监控Mimikatz和LSASS访问","W,L,M",["T1003.001","T1003.002","T1003.003","T1003.004"])
add("T1003.001","LSASS Memory","credential-access","攻击者从LSASS内存提取凭据(如Mimikatz)","监控LSASS异常访问；启用Credential Guard","W",sub=True)
add("T1003.002","Security Account Manager","credential-access","攻击者从SAM数据库提取哈希","监控SAM文件异常访问","W",sub=True)
add("T1003.003","NTDS","credential-access","攻击者从NTDS.dit提取域凭据","监控ntdsutil异常使用","W",sub=True)
add("T1003.004","LSA Secrets","credential-access","攻击者从LSA Secrets提取凭据","监控LSA Secrets注册表异常访问","W",sub=True)
add("T1110","Brute Force","credential-access","攻击者通过暴力破解获取凭据","监控异常登录失败模式","W,L,M,C",["T1110.001","T1110.003"])
add("T1110.001","Password Guessing","credential-access","攻击者猜测密码获取凭据","监控登录失败次数异常","W,L,M,C",sub=True)
add("T1110.003","Password Cracking","credential-access","攻击者离线破解密码","监控密码破解工具执行","W,L,M",sub=True)
add("T1558.001","Kerberoasting","credential-access","攻击者通过Kerberoasting获取服务账户凭据","监控异常TGS请求","W",sub=True)
add("T1552.001","Credentials in Files","credential-access","攻击者从文件搜索凭据","监控异常文件搜索","W,L,M",sub=True)

# 发现
add("T1087","Account Discovery","discovery","攻击者枚举账户信息","监控net user等枚举命令","W,L,M",["T1087.001","T1087.002"])
add("T1087.001","Local Account Discovery","discovery","攻击者枚举本地账户","监控本地账户枚举命令","W,L,M",sub=True)
add("T1087.002","Domain Account Discovery","discovery","攻击者枚举域账户","监控域账户枚举命令","W",sub=True)
add("T1082","System Information Discovery","discovery","攻击者收集系统信息","监控systeminfo命令","W,L,M")
add("T1046","Network Service Discovery","discovery","攻击者扫描网络服务","监控异常端口扫描","W,L,M")
add("T1018","Remote System Discovery","discovery","攻击者发现远程系统","监控net view/ping扫描","W,L,M")
add("T1083","File and Directory Discovery","discovery","攻击者搜索文件目录","监控异常文件搜索","W,L,M")
add("T1482","Domain Trust Discovery","discovery","攻击者发现域信任关系","监控nltest命令","W")

# 横向移动
add("T1021","Remote Services","lateral-movement","攻击者利用远程服务横向移动","监控异常RDP/SSH/SMB连接","W,L,M",["T1021.001","T1021.002","T1021.006"])
add("T1021.001","Remote Services: SSH","lateral-movement","攻击者利用SSH横向移动","监控异常SSH连接","L,M",sub=True)
add("T1021.002","Remote Services: SMB Pass-the-Hash","lateral-movement","攻击者利用SMB+PtH横向移动","监控445端口异常连接；检测PsExec","W",sub=True)
add("T1021.006","Remote Services: RDP","lateral-movement","攻击者利用RDP横向移动","监控异常RDP连接","W",sub=True)
add("T1570","Lateral Tool Transfer","lateral-movement","攻击者将工具转移到远程系统","监控异常文件共享","W,L,M")
add("T1210","Exploitation of Remote Services","lateral-movement","攻击者利用远程服务漏洞横向移动","监控远程漏洞利用","W,L,M")

# 收集
add("T1074","Data Staged","collection","攻击者暂存数据以便外传","监控异常临时文件创建","W,L,M")
add("T1005","Data from Local System","collection","攻击者从本地收集数据","监控异常文件拷贝","W,L,M")
add("T1039","Data from Network Shared Drive","collection","攻击者从网络共享收集数据","监控异常共享访问","W")
add("T1113","Screen Capture","collection","攻击者截取屏幕收集信息","监控截屏工具执行","W,L,M")
add("T1056.001","Keylogging","collection","攻击者通过键盘记录收集输入","监控键盘记录API异常调用","W,L,M",sub=True)
add("T1560","Archive Collected Data","collection","攻击者压缩归档数据","监控异常数据压缩","W,L,M")

# 命令与控制
add("T1071","Application Layer Protocol","command-and-control","攻击者利用应用层协议C2通信","监控异常协议使用","W,L,M",["T1071.001","T1071.004"])
add("T1071.001","Web Protocols","command-and-control","攻击者利用HTTP/HTTPS C2通信","监控异常HTTPS流量","W,L,M",sub=True)
add("T1071.004","DNS","command-and-control","攻击者利用DNS C2通信","监控异常DNS查询模式","W,L,M",sub=True)
add("T1573","Encrypted Channel","command-and-control","攻击者使用加密通道C2通信","监控异常加密流量","W,L,M",["T1573.001"])
add("T1573.001","Symmetric Cryptography","command-and-control","攻击者使用对称加密C2通信","关注加密流量异常模式","W,L,M",sub=True)
add("T1105","Ingress Tool Transfer","command-and-control","攻击者通过C2传输工具","监控异常文件下载","W,L,M")

# 数据外传
add("T1048","Exfiltration Over Alternative Protocol","exfiltration","攻击者使用非标准协议外传数据","监控异常协议和大量数据传输","W,L,M")
add("T1041","Exfiltration Over C2 Channel","exfiltration","攻击者通过C2通道外传数据","监控C2通道数据量异常增长","W,L,M")
add("T1567.002","Exfiltration to Cloud Storage","exfiltration","攻击者上传数据到云存储外传","监控异常云存储上传","W,L,M",sub=True)

# 影响
add("T1486","Data Encrypted for Impact","impact","攻击者加密数据造成破坏(勒索软件)","监控异常文件加密行为","W,L,M")
add("T1489","Disk Wipe","impact","攻击者擦除磁盘数据","监控磁盘擦除命令","W,L,M")
add("T1490","Inhibit System Recovery","impact","攻击者禁用系统恢复阻止数据恢复","监控vssadmin delete shadows命令","W")

# 替换平台缩写
for t in techniques:
    plat_map = {"W":"Windows","L":"Linux","M":"macOS","C":"Cloud"}
    t["platforms"] = [plat_map.get(p,p) for p in t["platforms"].split(",")]

with open(DATA_DIR / "enterprise_attack_simplified.json", "w", encoding="utf-8") as f:
    json.dump(techniques, f, ensure_ascii=False, indent=2)

print(f"Generated {len(techniques)} MITRE ATT&CK techniques")
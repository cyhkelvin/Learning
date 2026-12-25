---
title: WSL
track: infra
stage: 系統
type: tech
prereq: [infra/linux]
status: learning
tags: [windows, wsl]
sources: []
---

在 Windows 裡執行 [[infra/linux|Linux]] 環境，不必另開虛擬機。

## path 
  - [reference](https://www.cnblogs.com/lepeCoder/p/wsl_dir.html)
  - `C:\Users\<UserName>\AppData\Local\Packages\CanonicalGroupLimited.Ubuntu18.04onWindows_79rhkp1fndgsc\LocalState\rootfs`
  - `\\wsl$` can manipulate directory


## notes

安裝 Anaconda 的步驟見 [[foundations/tools/conda|Conda 環境管理]]。

### release removed space in subsystem
- [reference](https://zhuanlan.zhihu.com/p/358528257)
- find vhd file of wsl, usually storage in `%PROFILE%\AppData\Local\Packages\CanonicalGroupLimited.UbuntuonWindows_79rhkp1fndgsc\LocalState\`
- open powershell and command
  ``` bat
    wsl --shutdown
    diskpart
    # open window Diskpart
    select vdisk file="C:\WSL-Distros\…\ext4.vhdx"
    attach vdisk readonly
    compact vdisk
    detach vdisk
    exit
  ```
